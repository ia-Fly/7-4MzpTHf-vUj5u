#!/usr/bin/env python3
"""TikTok @situation.douteus et YouTube Shorts @situation.douteuse via Zernio (API v2, gratuit jusqu'à 2 comptes).

  python3 tools/zernio.py cle                          enregistre la clé API (saisie masquée) dans ~/.config/zernio.env (600)
  python3 tools/zernio.py compte [--youtube]           compte connecté et état
  python3 tools/zernio.py post EPISODE_ID [--youtube]  publie TOUT DE SUITE en public une vidéo déjà sortie sur Instagram
  python3 tools/zernio.py auto [--youtube] [--simule]  reprend ce qui vient de sortir sur Instagram (timers tiktok-publish, youtube-publish)
  python3 tools/zernio.py etat [--youtube]             ce qui a été envoyé

Sans --youtube : TikTok. `auto` ne prend que les vidéos sorties sur Instagram APRÈS son premier lancement, une par passage,
jamais deux fois la même. Suivi : ~/studio-local/{tiktok,youtube}/etat.json.
Pauses : ~/studio-local/PAUSE (tout) ou ~/studio-local/{tiktok,youtube}/PAUSE (un seul réseau).
"""
import datetime as dt, fcntl, getpass, hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

API = "https://api.zernio.com/v2"
CLE = Path.home() / ".config/zernio.env"
STUDIO = Path.home() / "studio-local"
REPO = Path(__file__).resolve().parents[1]
FF = REPO / "formats/funfacts"
R = "youtube" if "--youtube" in sys.argv else "tiktok"
NOM = {"tiktok": "TikTok", "youtube": "YouTube"}[R]
ETAT = STUDIO / R / "etat.json"
PARIS = ZoneInfo("Europe/Paris")
ESSAIS = 3


class Erreur(Exception):
    pass


def dossier(num):
    """sNN = schéma animé, pNN = 8-bit, sinon fun fact."""
    s = {"s": "schema", "p": "pixel"}.get(num[0])
    return REPO / "formats" / s / num if s else FF / f"ep{num}"


def maintenant(): return dt.datetime.now(PARIS).isoformat(timespec="seconds")
def log(*a): print(f"{dt.datetime.now(PARIS):%Y-%m-%d %H:%M:%S}", *a, flush=True)


def cle():
    if CLE.exists():
        for l in CLE.read_text().splitlines():
            if l.startswith("ZERNIO_API_KEY=") and l.split("=", 1)[1].strip(): return l.split("=", 1)[1].strip()
    raise Erreur(f"pas de clé dans {CLE} : lance « python3 tools/zernio.py cle »")


def appel(methode, chemin, corps=None, idem=None, params=None):
    url = API + chemin + ("?" + urllib.parse.urlencode(params) if params else "")
    h = {"Authorization": "Bearer " + cle(), "Accept": "application/json", "User-Agent": "studio-publish/1.0"}
    if corps is not None: h["Content-Type"] = "application/json"
    if idem: h["Idempotency-Key"] = idem
    d = json.dumps(corps).encode() if corps is not None else None
    for essai in range(3):                        # la clé d'idempotence rend les nouveaux essais sans danger
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=d, headers=h, method=methode), timeout=120) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "replace")
            if (e.code == 429 or e.code >= 500) and essai < 2: time.sleep(5 * (essai + 1)); continue
            try: j = json.loads(txt)["error"]; txt = f"{j.get('code')} : {j.get('message')}"
            except Exception: pass
            raise Erreur(f"HTTP {e.code} {txt[:400]}")
        except OSError as e:
            if essai < 2: time.sleep(5 * (essai + 1)); continue
            raise Erreur(f"réseau : {e}")


def compte():
    L = [a for a in appel("GET", "/accounts", params={"platform": R})["data"] if a["platform"] == R]
    if len(L) != 1: raise Erreur(f"{len(L)} compte {NOM} connecté sur Zernio (il en faut exactement un)")
    a = L[0]
    if a.get("status") != "connected" or a.get("needsReconnection"):
        raise Erreur(f"compte {NOM} @{a.get('username')} à reconnecter sur zernio.com ({a.get('status')})")
    return a


def envoie(video, idem):
    video = Path(video); n = video.stat().st_size
    u = appel("POST", "/media/uploads", {"filename": video.name, "contentType": "video/mp4", "size": n}, idem)
    if u.get("uploadUrl") and u.get("status") != "completed":
        if not u["uploadUrl"].startswith(("https://", "http://127.0.0.1:")): raise Erreur("adresse d'envoi non chiffrée")
        # adresse signée : la clé API n'est PAS envoyée au stockage
        req = urllib.request.Request(u["uploadUrl"], data=video.read_bytes(), method="PUT", headers={"Content-Type": "video/mp4"})
        try: urllib.request.urlopen(req, timeout=600).read()
        except OSError as e: raise Erreur(f"envoi de la vidéo : {e}")
        u = appel("POST", f"/media/uploads/{urllib.parse.quote(str(u.get('id') or u.get('uploadId')), safe='')}/complete")
    return u["url"]


def charge():
    return json.load(open(ETAT)) if ETAT.exists() else {"depuis": maintenant(), "videos": {}}


def sauve(E):
    ETAT.parent.mkdir(exist_ok=True); t = ETAT.with_suffix(".tmp")
    t.write_text(json.dumps(E, ensure_ascii=False, indent=1)); os.replace(t, ETAT)


def sorties():
    """Vidéos automatiques déjà publiées sur Instagram, la plus ancienne d'abord."""
    out = []
    for h in json.load(open(REPO / "state.json")).get("history", []):
        if h.get("auto") and h.get("network") == "instagram" and h.get("ep"):
            q = dt.datetime.fromisoformat(f"{h['date']}T{h['time'][:5]}:59").replace(tzinfo=PARIS)
            out.append((q, h["id"], str(h["ep"])))
    return sorted(out)


def texte(ep):
    leg, src = (ep.get("legende") or "").strip(), (ep.get("source_nom") or "").strip()
    if len(leg) < 40 or "#" not in leg or "IA" not in leg or not src: raise Erreur("description absente ou incomplète")
    t = f"{leg}\n\nSource : {src}"
    if len(t) > 2200: raise Erreur("description de plus de 2 200 caractères")
    return t


def releve(v):
    """Met à jour l'état d'une vidéo envoyée."""
    p = appel("GET", f"/posts/{v['post_id']}"); leg = next((x for x in p.get("platforms", []) if x.get("accountId") == v["compte"]), {})
    v["statut"] = leg.get("status") or p.get("status"); v["url"] = leg.get("platformPostUrl") or v.get("url")
    if leg.get("error"): v["erreur"] = leg["error"].get("message", "")[:400]
    return v


def titre(ep):
    """Titre YouTube : l'accroche écrite pour la vidéo, 100 caractères au plus."""
    t = " ".join((ep.get("titre") or "").replace("<", "").replace(">", "").split())
    if not t: raise Erreur("titre absent")
    return t if len(t) <= 100 else t[:99].rsplit(" ", 1)[0] + "…"


def options(ep):
    if R == "youtube":                            # vertical et moins de 3 min : YouTube le classe seul en Short
        return {"title": titre(ep), "visibility": "public", "madeForKids": False, "containsSyntheticMedia": True, "categoryId": "27"}
    return {"privacyLevel": "PUBLIC_TO_EVERYONE", "allowComment": True, "allowDuet": True, "allowStitch": True,
            "contentPreviewConfirmed": True, "expressConsentGiven": True,       # accord de Matis (activation du timer)
            "videoMadeWithAi": True, "videoCoverTimestampMs": 500}


def publie(E, vid, num):
    d = dossier(num); f = d / "build/final.mp4"; ep = json.load(open(d / "episode.json"))
    if ep.get("id") != vid or not f.is_file(): raise Erreur(f"vidéo introuvable pour {vid} (ep{num})")
    v = E["videos"].setdefault(vid, {"ep": num, "essais": 0})
    if v.get("post_id"): raise Erreur(f"{vid} déjà envoyée sur {NOM}")
    t, opt, a = texte(ep), options(ep), compte()
    pre = "" if R == "tiktok" else R + "-"        # clés distinctes par réseau
    v["essais"] += 1; sauve(E)
    emp = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
    url = envoie(f, f"media-{pre}{vid[:80]}-{emp}-{v['essais']}")
    p = appel("POST", "/posts", {
        "content": t, "publishNow": True, "externalId": f"funfacts-{pre}{vid}", "mediaItems": [{"type": "video", "url": url}],
        "platforms": [{"platform": R, "accountId": a["id"], "platformOptions": opt}]}, f"post-{pre}{vid}")
    v.update(post_id=p["id"], compte=a["id"], statut=p.get("status"), envoye_le=maintenant()); v.pop("erreur", None); sauve(E)
    log(f"{NOM} : {vid} (ép. {num}) envoyée à Zernio, post {p['id']}", *(f"⚠ {w}" for w in p.get("warnings") or []))
    for _ in range(20):                           # TikTok traite la vidéo : on attend jusqu'à 5 min
        releve(v); sauve(E)
        if v["statut"] in ("published", "failed", "cancelled"): break
        time.sleep(ATTENTE)
    log(f"{NOM} : {vid} -> {v['statut']} {v.get('url') or ''} {v.get('erreur') or ''}".rstrip())
    return v["statut"]


ATTENTE = 15


def auto(simule=False):
    if (STUDIO / "PAUSE").exists() or (STUDIO / R / "PAUSE").exists(): return log(f"{NOM} : en pause")
    neuf = not ETAT.exists(); E = charge()
    if neuf and not simule: sauve(E); log(f"{NOM} : activé, seules les sorties Instagram après {E['depuis']} seront reprises")
    if not simule:
        for vid, v in E["videos"].items():        # liens et états encore en attente
            if v.get("post_id") and (v.get("statut") in (None, "pending", "processing", "uploading", "scheduled", "publishing") or
                                     (v.get("statut") == "published" and not v.get("url"))):
                avant = v.get("statut")
                try: releve(v); sauve(E)
                except Erreur as e: log(f"{NOM} : suivi de {vid} impossible, {e}")
                if v.get("statut") != avant: log(f"{NOM} : {vid} -> {v['statut']} {v.get('url') or ''}")
    dep = dt.datetime.fromisoformat(E["depuis"])
    for q, vid, num in sorties():
        v = E["videos"].get(vid, {})
        if q < dep or v.get("post_id") or v.get("essais", 0) >= ESSAIS: continue
        if simule: return log(f"simulation : {vid} (ép. {num}) serait publiée sur {NOM}")
        try: return publie(E, vid, num)
        except (Erreur, OSError, KeyError) as e:
            E["videos"].setdefault(vid, {"ep": num, "essais": 0})["erreur"] = str(e)[:400]; sauve(E)
            log(f"✗ {NOM} : {vid} : {e}"); sys.exit(1)
    if simule: log("simulation : rien à publier")


def main():
    act = sys.argv[1] if len(sys.argv) > 1 else ""
    if act == "cle":
        k = getpass.getpass("Clé API Zernio (rien ne s'affiche) : ").strip()
        if len(k) < 20 or any(c.isspace() for c in k): raise Erreur("clé invalide, rien n'a été écrit")
        fd = os.open(CLE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f: f.write(f"ZERNIO_API_KEY={k}\n")
        os.chmod(CLE, 0o600); print(f"clé enregistrée dans {CLE}"); act = "compte"
    if act == "compte":
        a = compte(); print(f"{NOM} connecté : @{a['username']} ({a['status']})"); return
    if act == "etat":
        E = charge(); print("activé depuis", E["depuis"] if ETAT.exists() else "jamais")
        for k, v in E["videos"].items(): print(f"ép. {v['ep']} {k} : {v.get('statut', 'pas envoyée')} {v.get('url') or ''} {v.get('erreur') or ''}")
        return
    if act not in ("post", "auto"): sys.exit(__doc__)
    if act == "auto" and "--simule" in sys.argv: return auto(True)
    (STUDIO / R).mkdir(exist_ok=True)
    with open(STUDIO / R / ".lock", "w") as lk:
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: return log(f"{NOM} : déjà en cours")
        if act == "auto": return auto()
        if len(sys.argv) < 3: sys.exit(__doc__)
        x = next((s for s in sorties() if s[1] == sys.argv[2]), None)
        if not x: raise Erreur("cette vidéo n'est pas encore sortie sur Instagram")
        if publie(charge(), x[1], x[2]) == "failed": sys.exit(1)


if __name__ == "__main__":
    try: main()
    except Erreur as e: log(f"✗ {e}"); sys.exit(1)
