"""Ouvre un sujet dans Chromium, coupé du réseau et du disque (seul formats/schema est servi), et en tire images ou vidéo."""
import asyncio, contextlib, subprocess
from pathlib import Path
from playwright.async_api import async_playwright
FORMATS = Path(__file__).resolve().parents[2]


def engine(dossier):
    """formats/pixel/... -> moteur pixel, sinon moteur des schémas."""
    return FORMATS / ("pixel" if (FORMATS / "pixel") in Path(dossier).resolve().parents else "schema") / "engine"


@contextlib.asynccontextmanager
async def navigateur():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        try: yield b
        finally: await b.close()


async def page(b, dossier, erreurs):
    dossier = Path(dossier).resolve(); g = engine(dossier); p = await b.new_page(viewport={"width": 1080, "height": 1920})
    p.on("pageerror", lambda e: erreurs.append(str(e)[:400]))
    async def sert(r):
        u = r.request.url
        f = {"http://local/": g/"scene.html", "http://local/engine/base.js": g/"base.js", "http://local/engine/cadre.js": g/"cadre.js",
             "http://local/SUJET/sujet.js": dossier/"sujet.js"}.get(u)
        await (r.fulfill(path=f) if f else r.abort())
    await p.route("**/*", sert); await p.goto("http://local/")
    try: await p.wait_for_function("window.__ready===true", timeout=15000)
    except Exception: erreurs.append("la scène ne s'affiche pas (erreur JS ou boucle infinie)")
    return p


async def _tranche(b, d, i0, i1, fps, out):
    err = []; p = await page(b, d, err)
    ff = await asyncio.create_subprocess_exec("ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-threads", "2",
        "-preset", "medium", "-crf", "16", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", str(out), stdin=subprocess.PIPE)
    for i in range(i0, i1):
        await p.evaluate(f"render({i / fps})"); ff.stdin.write(await p.screenshot(type="jpeg", quality=96)); await ff.stdin.drain()
    ff.stdin.close()
    if await ff.wait() or err: raise RuntimeError(f"rendu : {err or 'ffmpeg'}")


async def video(dossier, duree, sortie, fps=60):
    n = round(duree * fps); t = [Path(sortie).with_name(f"tranche{k}.mp4") for k in (0, 1)]
    async with navigateur() as b: await asyncio.gather(_tranche(b, dossier, 0, n // 2, fps, t[0]), _tranche(b, dossier, n // 2, n, fps, t[1]))
    l = Path(sortie).with_name("tranches.txt"); l.write_text("".join(f"file '{x}'\n" for x in t))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(l), "-c", "copy", str(sortie)], check=True)
    for x in (*t, l): x.unlink()
