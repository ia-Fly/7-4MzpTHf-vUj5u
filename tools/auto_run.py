#!/usr/bin/env python3
"""Pilote autonome des fun facts : file GitHub -> vidéo prête -> publication Instagram. Aucune IA dans la boucle.

  python3 tools/auto_run.py prepare     si moins de STOCK vidéos prêtes : prend le scénario suivant de la file,
                                        le valide (tools/queue_check.py), fabrique la vidéo (make), contrôle
                                        (images, boucle, transcription). Échec -> file/rejetes/ + raison.
  python3 tools/auto_run.py publish     publie la plus ancienne vidéo prête sur Instagram (dans le plafond du jour),
                                        archive le scénario dans file/publies/, met à jour state.json, commit + push.
  python3 tools/auto_run.py status      file, prêtes, publiées aujourd'hui, plafond.

Plafond par jour : state.json > funfacts_auto.par_jour (plafond de sécurité ; la cadence vient du timer funfacts-publish). Pause : créer le fichier ~/studio-local/PAUSE.
Journal : ~/studio-local/logs/auto_run.log
"""
import datetime as dt, fcntl, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
FF = REPO / "formats/funfacts"
FILE, PUB, REJ = FF / "file", FF / "file/publies", FF / "file/rejetes"
STATE = REPO / "state.json"
STUDIO = Path.home() / "studio-local"
os.environ.setdefault("ASR_DIR", str(STUDIO / "cache/asr"))     # modèle du contrôle de transcription
LOG = STUDIO / "logs/auto_run.log"
PY = str(STUDIO / "venvs/studio/bin/python")
PARIS = ZoneInfo("Europe/Paris")
STOCK = 5                       # vidéos prêtes d'avance
CATS = ["objet", "quotidien", "voiture", "famille", "probleme", "metiers"]
TRAILER = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"


def log(*a):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    line = dt.datetime.now(PARIS).strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True)
    with open(LOG, "a") as f: f.write(line + "\n")


def sh(cmd, cwd=REPO, check=True, timeout=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))[:120]} -> {r.returncode}\n{(r.stdout + r.stderr)[-1500:]}")
    return r


import contextlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voix_choix import choisir  # noqa: E402


@contextlib.contextmanager
def glock():
    with open(STUDIO / ".auto_run_git.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(f, fcntl.LOCK_UN)


def git_sync():
    with glock(): _git_sync()


def _git_sync():
    sh(["git", "pull", "-q", "--rebase", "--autostash", "origin", "studio"], timeout=120)


def git_push(paths, msg):
    with glock(): _git_push(paths, msg)


def _git_push(paths, msg):
    sh(["git", "add", "-A", "--", *map(str, paths)])
    if not sh(["git", "diff", "--cached", "--quiet"], check=False).returncode:
        return
    sh(["git", "commit", "-q", "-m", f"{msg}\n\n{TRAILER}"])
    for _ in range(3):
        if not sh(["git", "push", "-q", "origin", "studio"], check=False, timeout=120).returncode:
            return
        sh(["git", "pull", "-q", "--rebase", "origin", "studio"], check=False, timeout=120); time.sleep(5)
    log("⚠ push impossible (sera repoussé au prochain passage)")


def state():
    S = json.load(open(STATE))
    S.setdefault("funfacts_auto", {"par_jour": 5, "pret": []})
    return S


def save_state(S):
    json.dump(S, open(STATE, "w"), ensure_ascii=False, indent=2); open(STATE, "a").write("\n")


def ep_dirs():
    return sorted((int(m.group(1)), d) for d in FF.glob("ep*") if (m := re.fullmatch(r"ep(\d+)", d.name)))


def next_item(S):
    items = sorted(FILE.glob("*.json"))
    if not items: return None
    pub = sorted(PUB.glob("*.json"), key=lambda p: json.load(open(p)).get("publie_le", ""))
    last = [json.load(open(p)).get("categorie") for p in pub[-1:]] + [x["categorie"] for x in S["funfacts_auto"]["pret"][-1:]]
    last = last[-1] if last else None
    order = CATS[CATS.index(last) + 1:] + CATS[:CATS.index(last) + 1] if last in CATS else CATS
    for c in order:                                    # rotation des catégories
        meme = [p for p in items if json.load(open(p)).get("categorie") == c]
        if meme:                                       # le sujet au plus fort potentiel d'abord
            return max(meme, key=lambda p: json.load(open(p)).get("potentiel", 0))
    return items[0]


def reject(p, why):
    REJ.mkdir(parents=True, exist_ok=True)
    ep = json.load(open(p)); ep["rejet"] = {"le": dt.datetime.now(PARIS).isoformat(timespec="seconds"), "raison": why[-1500:]}
    json.dump(ep, open(REJ / p.name, "w"), ensure_ascii=False, indent=1); p.unlink()
    log("✗ rejeté", p.name, "—", why.splitlines()[0][:200])


def voix_ok(score, wer):
    """Le petit Whisper (score) entend mal des voix correctes : sous 0,85, c'est le Whisper medium (wer) qui tranche.
    Sous 0,65, la piste est abîmée quoi qu'il arrive."""
    return score >= .85 or (score >= .65 and wer <= .10)


def prepare():
    git_sync(); S = state(); A = S["funfacts_auto"]
    if len(A["pret"]) >= STOCK:
        log(f"prepare : déjà {len(A['pret'])} vidéos prêtes"); return
    for _ in range(5):
        p = next_item(S)
        if not p:
            log("prepare : file vide"); return
        r = sh([sys.executable, "tools/queue_check.py", str(p)], check=False, timeout=300)
        if r.returncode:
            reject(p, r.stdout); git_push([FILE], f"Fun facts auto : rejet de {p.stem} (contrôle du scénario)"); continue
        n = max([k for k, _ in ep_dirs()] + [0]) + 1
        N = f"{n:02d}"; d = FF / f"ep{N}"; d.mkdir()
        ep = json.load(open(p)); ep["num"] = n
        ep["voix"], why = choisir(ep)              # homme ou femme selon le sujet
        json.dump(ep, open(d / "episode.json", "w"), ensure_ascii=False, indent=1)
        log(f"prepare : {p.stem} -> ep{N} ({ep['categorie']}, voix {ep['voix']} : {why})")
        try:
            t0 = time.time()
            sh(["make", "-C", str(FF), f"N={N}", f"ep{N}/build/final.mp4"], timeout=3 * 3600)
            b = d / "build"; txt = sh([PY, "-c", "import json,sys;sys.path.insert(0,'formats/funfacts/engine');"
                                       "from script_utils import clean;print(clean(json.load(open(sys.argv[1]))['script']))", str(d / "episode.json")]).stdout.strip()
            sh([PY, "tools/check_video.py", str(b / "final.mp4"), str(b / "planche.jpg")], timeout=600)
            sh([PY, "tools/loop_check.py", str(b / "final.mp4")], timeout=600)
            r = sh([PY, "tools/accroche_check.py", str(b / "final.mp4"), str(b / "voix_seule.wav")], timeout=600)
            log("  " + r.stdout.strip())
            r = sh([PY, "tools/asr_check.py", str(b / "voix_seule.wav"), txt, "--lang", "fr"], check=False, timeout=1800)
            (b / "asr_voix.txt").write_text(r.stdout)
            m = re.search(r"score ([\d.]+)", r.stdout)
            wer = json.load(open(b / "voix.json")).get("wer_global", 1) if (b / "voix.json").exists() else 1
            if m and not voix_ok(float(m.group(1)), wer):
                raise RuntimeError(f"transcription trop éloignée du script (petit Whisper {m.group(1)}, écart Whisper medium {wer})\n" + r.stdout)
            if r.returncode == 1 and not m: raise RuntimeError("contrôle de transcription en erreur\n" + r.stdout + r.stderr)
            if r.returncode == 2: log("  ⚠ contrôle de transcription indisponible")
        except Exception as e:
            shutil.rmtree(d, ignore_errors=True); reject(p, str(e))
            git_push([FILE], f"Fun facts auto : rejet de {p.stem} (fabrication)"); continue
        dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(d / "build/final.mp4")]).stdout)
        with glock():
            S = state(); A = S["funfacts_auto"]          # relu : une publication a pu passer pendant la fabrication
            A["pret"].append({"id": p.stem, "ep": N, "categorie": ep["categorie"], "duree_s": round(dur, 1),
                          "pret_le": dt.datetime.now(PARIS).isoformat(timespec="seconds")})
            p.unlink(); save_state(S)
        git_push([FILE, d / "episode.json", STATE], f"Fun facts auto : ép. {N} prêt ({p.stem})")
        log(f"prepare : ep{N} prêt, {dur:.1f} s, fabriqué en {(time.time() - t0) / 60:.0f} min")
        return


def published_today(S):
    today = dt.datetime.now(PARIS).date().isoformat()
    return [h for h in S.get("history", []) if h.get("date") == today and h.get("network") == "instagram" and h.get("auto")]


def publish():
    git_sync(); S = state(); A = S["funfacts_auto"]
    if not A["pret"]:
        log("publish : aucune vidéo prête"); return
    if len(published_today(S)) >= A.get("par_jour", 5):
        log(f"publish : plafond du jour atteint ({A.get('par_jour', 5)})"); return
    it = A["pret"][0]; d = FF / f"ep{it['ep']}"; ep = json.load(open(d / "episode.json"))
    leg, src = (ep.get("legende") or "").strip(), (ep.get("source_nom") or "").strip()
    if len(leg) < 40 or "#" not in leg or "IA" not in leg or not src:   # jamais de vidéo sans description
        log(f"✗ publish : ép. {it['ep']} NON publié, description absente ou incomplète (texte, hashtags, mention IA, source)")
        sys.exit(1)
    cap = f"{leg}\n\nSource : {src}"
    capf = d / "build/legende.txt"; capf.write_text(cap)
    for essai in range(3):
        r = sh([sys.executable, "tools/ig_publish.py", "post", str(d / "build/final.mp4"), "--caption-file", str(capf),
                "--thumb-ms", "0"], check=False, timeout=600)
        log("publish :", r.stdout.strip().replace("\n", " | "), r.stderr.strip()[-300:])
        # nouvel essai seulement si l'échec a eu lieu AVANT la mise en ligne (sinon risque de doublon)
        if r.returncode == 0 or "traitement Meta : OK" in r.stdout or essai == 2: break
        time.sleep(90)
    m = re.search(r"publié : (\S+) \| media id (\d+)", r.stdout)
    if not m:
        with glock():
            S = state(); A = S["funfacts_auto"]
            A.setdefault("echecs", []).append({"ep": it["ep"], "le": dt.datetime.now(PARIS).isoformat(timespec="seconds"),
                                               "erreur": (r.stdout + r.stderr)[-400:]})
            save_state(S)
        git_push([STATE], f"Fun facts auto : échec de publication ép. {it['ep']}"); return
    now = dt.datetime.now(PARIS)
    with glock():
        S = state(); A = S["funfacts_auto"]              # relu : une fabrication a pu finir pendant l'envoi
        S.setdefault("history", []).append({"date": now.date().isoformat(), "network": "instagram", "id": it["id"],
            "format": "funfacts-local-auto", "series": "FUN FACTS", "ep": it["ep"], "duration_s": it["duree_s"],
            "time": now.strftime("%H:%M Europe/Paris"), "url": m.group(1), "media_id": m.group(2), "auto": True, "voix": ep.get("voix")})
        A["pret"] = [x for x in A["pret"] if x["ep"] != it["ep"]]
        ep["publie_le"] = now.isoformat(timespec="seconds"); ep["url"] = m.group(1)
        PUB.mkdir(parents=True, exist_ok=True)
        json.dump(ep, open(PUB / f"{it['id']}.json", "w"), ensure_ascii=False, indent=1)
        save_state(S)
    git_push([FILE, STATE], f"Fun facts auto : ép. {it['ep']} publié sur Instagram ({it['id']})")


def status():
    S = state(); A = S["funfacts_auto"]
    print(f"file : {len(list(FILE.glob('*.json')))} scénarios | prêtes : {[x['ep'] for x in A['pret']]} | "
          f"publiées aujourd'hui : {len(published_today(S))}/{A.get('par_jour', 5)} | rejetés : {len(list(REJ.glob('*.json')))}"
          + (" | PAUSE" if (STUDIO / "PAUSE").exists() else ""))


def main():
    act = sys.argv[1] if len(sys.argv) > 1 else ""
    if act == "status": return status()
    if act not in ("prepare", "publish"): sys.exit(__doc__)
    if (STUDIO / "PAUSE").exists():
        log(f"{act} : en pause (~/studio-local/PAUSE)"); return
    lock = open(STUDIO / f".auto_run_{act}.lock", "w")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError: log(f"{act} : déjà en cours"); return
    try:
        (prepare if act == "prepare" else publish)()
    except Exception as e:
        log(f"✗ {act} : {e}"); sys.exit(1)


if __name__ == "__main__":
    main()
