#!/usr/bin/env python3
"""Pilote des séries « schémas animés » (1 jour sur 2 vers 16 h) et « 8-bit » (le mardi vers 16 h, option --serie pixel), à côté des fun facts.

  python3 tools/schema_run.py prepare [--theme T] [--sujet "idée"]   garde STOCK vidéos prêtes : Claude écrit un sujet, contrôle
        automatique (schema_check.py), relecture par un second Claude, une reprise au besoin, puis rendu et contrôles vidéo.
  python3 tools/schema_run.py fabrique sNN    rend un dossier déjà écrit et le met dans les vidéos prêtes
  python3 tools/schema_run.py publish         publie la plus ancienne prête si INTERVALLE jours sont passés (timer schema-publish)
  python3 tools/schema_run.py refuse sNN      retire une vidéo prête (Matis n'en veut pas)
  python3 tools/schema_run.py status
Réglages : state.json > schema_auto, pixel_auto (debut, intervalle_jours, jour : 1 = mardi). Le mardi, le 8-bit prend le créneau ; un schéma ne sort que s'il n'y a pas de 8-bit prêt.
Pauses : ~/studio-local/PAUSE (tout), ~/studio-local/schema/PAUSE ou ~/studio-local/pixel/PAUSE (une série).
TikTok et YouTube suivent par leurs timers habituels (zernio.py). Journal : ~/studio-local/logs/auto_run.log
"""
import asyncio, datetime as dt, fcntl, json, os, re, shutil, subprocess, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; PY = Path.home() / "studio-local/venvs/studio/bin/python"
if Path(sys.prefix).resolve() != PY.parent.parent.resolve(): os.execv(PY, [str(PY), *sys.argv])
sys.path[:0] = [str(REPO / "tools"), str(REPO / "formats/schema/engine")]
from auto_run import STATE, STUDIO, PARIS, git_push, git_sync, glock, log, save_state, sh, state  # noqa: E402
import moteur, schema_check, son  # noqa: E402
SERIE = "pixel" if "--serie" in sys.argv and sys.argv[sys.argv.index("--serie") + 1] == "pixel" else "schema"
PRE, NOM, FPS = {"schema": ("s", "SCHÉMAS", 60), "pixel": ("p", "8-BIT", 30)}[SERIE]
DEFAUT = {"schema": {"debut": "2026-12-31", "intervalle_jours": 2}, "pixel": {"debut": "2027-01-05", "intervalle_jours": 7, "jour": 1}}
SC = REPO / "formats" / SERIE; BR = SC / "brouillons"; REF = SC / "refuses"
STOCK = {"schema": 3, "pixel": 2}[SERIE]


def auto(S, serie=SERIE): return S.setdefault(f"{serie}_auto", {**DEFAUT[serie], "pret": []})
def maintenant(): return dt.datetime.now(PARIS)


def claude(consigne, outils, minutes):
    env = dict(os.environ); env["PATH"] = f"{Path.home()}/.local/bin:" + env.get("PATH", "")
    f = Path.home() / ".config/claude-refill.env"
    if f.exists():
        for l in f.read_text().splitlines():
            if "=" in l and not l.startswith("#"): k, v = l.removeprefix("export ").split("=", 1); env[k.strip()] = v.strip().strip("\"'")
    r = subprocess.run(["claude", "-p", consigne, "--allowedTools", *outils], cwd=REPO, env=env, capture_output=True, text=True, timeout=minutes * 60, stdin=subprocess.DEVNULL)
    with open(STUDIO / "logs/schema_claude.log", "a") as g: g.write(f"\n=== {maintenant():%F %T} (code {r.returncode})\n{r.stdout[-6000:]}\n{r.stderr[-1500:]}\n")
    if r.returncode: raise RuntimeError(f"claude : code {r.returncode} {(r.stderr or r.stdout)[-300:]}")
    return r.stdout.strip()


def sujets():
    L = []
    for f in sorted(SC.glob(f"{PRE}[0-9]*/episode.json")) + sorted(REF.glob("*.json")): e = json.load(open(f)); L.append((f.parent.name, e["theme"], e["titre"]))
    return L


def theme_suivant():
    T = schema_check.THEMES[SERIE]; faits = [t for _, t, _ in sujets()]
    return min(T, key=lambda t: (faits.count(t), T.index(t)))          # le thème le moins vu : sujets variés


def ecrit(theme, idee):
    d = BR / f"b{maintenant():%Y%m%d%H%M%S}"; d.mkdir(parents=True); rel = d.relative_to(REPO)
    base = (SC / "ECRIRE.md").read_text().replace("{{ID}}", d.name).replace("{{THEME}}", theme).replace("{{SUJET}}", f"Sujet demandé : {idee}." if idee else "Le sujet est libre dans ce thème.")
    base += "\n\n## Sujets déjà faits ou refusés : n'en refais aucun\n" + "\n".join(f"- {t}" for _, _, t in sujets())
    outils = ["Read", "Glob", "Grep", "WebSearch", "WebFetch", f"Edit({rel}/**)", f"Write({rel}/**)", "Bash(python3 tools/schema_check.py:*)", "Bash(tools/source_grab.sh:*)"]
    consigne = base
    for tour in range(3):
        log(f"{NOM} : écriture, thème {theme}, passage {tour + 1}"); claude(consigne, outils, 75)
        P = schema_check.controle(d)
        if P: avis = "Contrôle automatique :\n" + "\n".join(P[:15])
        else:
            avis = claude((SC / "RELIRE.md").read_text().replace("{{DOSSIER}}", str(rel)), ["Read"], 20)
            if avis.splitlines()[-1].strip().strip("*`") == "VERDICT: OK": return d
        log(f"{NOM} : à reprendre —", avis.replace("\n", " ")[:400])
        consigne = base + f"\n\n## Reprise\nTon brouillon existe déjà dans `{rel}`. Corrige-le (ne repars pas de zéro sauf erreur de fond) d'après cet avis :\n{avis}"
    e = json.load(open(d / "episode.json")); e["refus"] = avis[-1500:]; REF.mkdir(exist_ok=True)
    (REF / f"{re.sub('[^a-z0-9-]', '', e['id'])[:60]}.json").write_text(json.dumps(e, ensure_ascii=False, indent=1)); shutil.rmtree(d)
    git_push([REF], f"{NOM} auto : sujet refusé ({e['id'][:60]})"); raise RuntimeError("sujet refusé après 3 passages")


def fabrique(d):
    E = json.load(open(d / "episode.json")); b = d / "build"; b.mkdir(exist_ok=True); num = d.name
    if P := schema_check.controle(d): raise RuntimeError("contrôle : " + " | ".join(P[:5]))
    async def lit():
        err = []
        async with moteur.navigateur() as n: p = await moteur.page(n, d, err); return await p.evaluate("[SUJET.duree, SUJET.sons]")
    T, sons = asyncio.run(lit())
    with open(STUDIO / ".auto_run_prepare.lock", "w") as lk:            # jamais en même temps que la voix des fun facts (RAM)
        fcntl.flock(lk, fcntl.LOCK_EX)
        son.bande(T, sons, int(num[1:]) if num[1:].isdigit() else 0, b / "son.wav", SERIE == "pixel"); asyncio.run(moteur.video(d, T, b / "muet.mp4", FPS))
    sh(["ffmpeg", "-v", "error", "-y", "-i", b / "muet.mp4", "-i", b / "son.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", b / "final.mp4"])
    sh(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", b / "final.mp4", "-frames:v", "1", "-q:v", "2", b / "couverture.jpg"])
    sh([PY, "tools/check_video.py", b / "final.mp4", b / "planche.jpg"]); sh([PY, "tools/loop_check.py", b / "final.mp4"]); (b / "muet.mp4").unlink(); (b / "son.wav").unlink()
    with glock():
        S = state(); A = auto(S); A["pret"] = [x for x in A["pret"] if x["ep"] != num] + [{"id": E["id"], "ep": num, "theme": E["theme"], "duree_s": T, "pret_le": maintenant().isoformat(timespec="seconds")}]; save_state(S)
    git_push([d / "episode.json", d / "sujet.js", STATE], f"{NOM} auto : {num} prêt ({E['id']})"); log(f"{NOM} : {num} prêt ({E['id']}, {T} s)")


def prepare(a):
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    git_sync(); n = len(auto(state())["pret"])
    if n >= STOCK and not opt("--sujet"): return log(f"{NOM} : déjà {n} prêts")
    d = ecrit(opt("--theme") or theme_suivant(), opt("--sujet"))
    fin = SC / f"{PRE}{max([int(x.name[1:]) for x in SC.glob(PRE + '[0-9]*')] + [0]) + 1:02d}"; shutil.move(d, fin); fabrique(fin)


def prochaine(S):
    """Date de la prochaine sortie : INTERVALLE jours après la dernière, jamais avant `debut`."""
    A = auto(S); j = [dt.date.fromisoformat(h["date"]) + dt.timedelta(days=A["intervalle_jours"]) for h in S.get("history", []) if h.get("format") == f"{SERIE}-auto"]
    j = max([dt.date.fromisoformat(A["debut"]), *j[-1:]])
    while "jour" in A and j.weekday() != A["jour"]: j += dt.timedelta(days=1)
    return j


def place_au_pixel(S, jour):
    """Vrai si le créneau de ce jour revient au 8-bit (bon jour, série commencée, vidéo prête, pas en pause)."""
    A = auto(S, "pixel")
    return SERIE == "schema" and jour.weekday() == A["jour"] and jour >= dt.date.fromisoformat(A["debut"]) and bool(A["pret"]) and not (STUDIO / "pixel/PAUSE").exists()


def publish():
    git_sync(); S = state(); A = auto(S); now = maintenant()
    if now.date() < prochaine(S): return log(f"{NOM} : prochaine sortie le {prochaine(S):%d/%m}")
    if "jour" in A and now.weekday() != A["jour"]: return log("8-bit : pas le bon jour")
    if any(h.get("date") == now.date().isoformat() and h.get("format") in ("schema-auto", "pixel-auto") for h in S.get("history", [])): return log("créneau de 16 h déjà pris")
    if place_au_pixel(S, now.date()): return log(f"{NOM} : mardi, place au 8-bit")
    if not A["pret"]: return log(f"{NOM} : aucune vidéo prête")
    it = A["pret"][0]; d = SC / it["ep"]; E = json.load(open(d / "episode.json")); cap = f"{E['legende'].strip()}\n\nSource : {E['source_nom']}"
    if "IA" not in cap or "#" not in cap: raise RuntimeError(f"{it['ep']} : description incomplète")
    f = d / "build/legende.txt"; f.write_text(cap)
    r = sh([sys.executable, "tools/ig_publish.py", "post", d / "build/final.mp4", "--caption-file", f, "--thumb-ms", "1000"], check=False, timeout=1500)
    log(f"{NOM} :", r.stdout.strip().replace("\n", " | "), r.stderr.strip()[-300:]); m = re.search(r"publié : (\S+) \| media id (\d+)", r.stdout)
    # échec après la mise en ligne possible : on ne réessaie jamais la même vidéo sans contrôle humain
    with glock():
        S = state(); A = auto(S); A["pret"] = [x for x in A["pret"] if x["ep"] != it["ep"]]
        if m: S.setdefault("history", []).append({"date": now.date().isoformat(), "network": "instagram", "id": it["id"], "format": f"{SERIE}-auto", "series": NOM, "ep": it["ep"],
                "duration_s": it["duree_s"], "time": now.strftime("%H:%M Europe/Paris"), "url": m[1], "media_id": m[2], "auto": True})
        else: A.setdefault("echecs", []).append({**it, "le": now.isoformat(timespec="seconds"), "erreur": (r.stdout + r.stderr)[-400:]})
        save_state(S)
    git_push([STATE], f"{NOM} auto : {it['ep']} " + ("publié sur Instagram" if m else "échec de publication"))
    if not m: sys.exit(1)


def refuse(num):
    with glock():
        S = state(); A = auto(S)
        if num not in [x["ep"] for x in A["pret"]]: sys.exit(f"{num} n'est pas dans les vidéos prêtes")
        A["pret"] = [x for x in A["pret"] if x["ep"] != num]; save_state(S)
    git_push([STATE], f"{NOM} : {num} retiré"); log(f"{NOM} : {num} retiré")


def main():
    a = sys.argv[1:]
    if "--serie" in a: i = a.index("--serie"); del a[i:i + 2]
    act = a[0] if a else ""
    if act == "status": S = state(); return print("prêts :", [(x["ep"], x["id"]) for x in auto(S)["pret"]], "| prochaine sortie :", prochaine(S), "vers 16 h")
    if act == "refuse" and len(a) == 2: return refuse(a[1])
    if act not in ("prepare", "publish", "fabrique"): sys.exit(__doc__)
    (STUDIO / SERIE).mkdir(exist_ok=True)
    if act != "fabrique" and ((STUDIO / "PAUSE").exists() or (STUDIO / SERIE / "PAUSE").exists()): return log(f"{NOM} : en pause")
    lk = open(STUDIO / f"{SERIE}/.{'publish' if act == 'publish' else 'prepare'}.lock", "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError: return log(f"{NOM} {act} : déjà en cours")
    try: publish() if act == "publish" else prepare(a) if act == "prepare" else fabrique(SC / a[1])
    except Exception as e: log(f"✗ {NOM} {act} : {e}"); sys.exit(1)


if __name__ == "__main__": main()
