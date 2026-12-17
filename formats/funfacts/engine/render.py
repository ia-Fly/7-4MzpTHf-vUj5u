#!/usr/bin/env python3
"""Rendu de la scène : Chromium headless (Playwright), horloge avancée image par image, JPEG -> ffmpeg.

  render.py TIMELINE.json OUT.mp4 [--workers N]          vidéo muette (H.264, 30 i/s)
  render.py TIMELINE.json PREFIXE --frames 0 3.5 24.4    images PNG PREFIXE_<t>.png

Les fichiers sont servis sans serveur HTTP : http://local/<chemin> -> racine du dépôt.
Rendu par tranches en parallèle (défaut : 2 tranches, ce PC n'a que 8 Go de RAM), puis concaténation sans réencodage.
"""
import argparse, asyncio, json, os, subprocess, sys, tempfile
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[3]          # racine du dépôt
SCENE = "http://local/formats/funfacts/engine/scene.html"


def url_for(tl):
    rel = Path(tl).resolve().relative_to(ROOT)
    return f"{SCENE}?tl=/{rel.as_posix()}"


async def open_page(p, tl):
    b = await p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--disable-gpu"])
    pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))

    async def serve(route):
        rel = route.request.url.split("http://local/", 1)[1].split("?")[0]
        f = ROOT / rel
        if f.is_file():
            await route.fulfill(path=str(f))
        else:
            await route.fulfill(status=404, body="")
    await pg.route("http://local/**", serve)
    await pg.goto(url_for(tl))
    await pg.wait_for_function("window.__ready === true || window.__error", timeout=60000)
    err = await pg.evaluate("window.__error || null")
    if err:
        raise SystemExit("erreur scène : " + err)
    return b, pg, errs


async def frame(pg, t):
    await pg.evaluate(f"render({t})")
    await pg.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")


async def preview(tl, prefix, times):
    async with async_playwright() as p:
        b, pg, errs = await open_page(p, tl)
        for ts in times:
            await frame(pg, float(ts))
            await pg.screenshot(path=f"{prefix}_{ts}.png")
        await b.close()
        if errs:
            print("erreurs page :", errs[:5])


async def slice_(tl, out, i0, i1, fps, idx):
    async with async_playwright() as p:
        b, pg, errs = await open_page(p, tl)
        ff = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg",
                               "-framerate", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
                               "-pix_fmt", "yuv420p", "-r", str(fps), out], stdin=subprocess.PIPE)
        for i in range(i0, i1):
            await frame(pg, i / fps)
            ff.stdin.write(await pg.screenshot(type="jpeg", quality=93))
            if (i - i0) % 90 == 0:
                print(f"[tranche {idx}] image {i}/{i1}", flush=True)
        ff.stdin.close(); ff.wait()
        await b.close()
        if ff.returncode:
            raise SystemExit(f"ffmpeg a échoué (tranche {idx})")
        if errs:
            print(f"[tranche {idx}] erreurs page :", errs[:5])


async def video(tl, out, workers):
    T = json.load(open(tl)); fps = T["fps"]; n = int(round(T["dur"] * fps))
    cuts = [round(n * k / workers) for k in range(workers + 1)]
    with tempfile.TemporaryDirectory() as td:
        parts = [os.path.join(td, f"p{k}.mp4") for k in range(workers)]
        await asyncio.gather(*[slice_(tl, parts[k], cuts[k], cuts[k + 1], fps, k) for k in range(workers)])
        lst = os.path.join(td, "l.txt")
        open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print(f"vidéo muette : {out} ({n} images, {T['dur']} s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=int(os.environ.get("RENDER_WORKERS", 2)))
    ap.add_argument("--frames", nargs="*")
    a = ap.parse_args()
    if a.frames:
        asyncio.run(preview(a.timeline, a.out, a.frames))
    else:
        asyncio.run(video(a.timeline, a.out, a.workers))


if __name__ == "__main__":
    main()
