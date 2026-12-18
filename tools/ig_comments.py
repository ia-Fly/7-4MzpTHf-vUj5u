#!/usr/bin/env python3
"""Bot commentaires Instagram @situation.douteuse : mot-clé en commentaire -> message privé + réponse publique.

  python3 tools/ig_comments.py run [--dry]   traite les nouveaux commentaires (--dry : montre, n'envoie rien)
  python3 tools/ig_comments.py status        compteurs
  python3 tools/ig_comments.py selftest      teste la détection du mot-clé (hors ligne)

Réglages : ~/studio-local/bot/config.json (créé au 1er lancement). Seuls les commentaires postérieurs à `depuis` comptent.
Une personne reçoit au plus UN message par mot-clé. La réponse publique n'est postée que si le message privé est parti.
Suivi local, jamais sur GitHub (contient des identifiants) : ~/studio-local/bot/suivi.json. Pause : créer ~/studio-local/bot/PAUSE.
Règle Meta : une seule réponse privée par commentaire, dans les 7 jours.
"""
import datetime as dt, fcntl, json, os, random, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://graph.facebook.com/v23.0"
ENV = Path.home() / ".config/ig-api.env"
BOT = Path.home() / "studio-local/bot"
CONF, SUIVI = BOT / "config.json", BOT / "suivi.json"
DEFAUT = {
    "mots": ["PROMPT"],            # reconnu n'importe où dans le commentaire (mot entier, pluriel accepté)
    "mots_seuls": ["IA"],          # reconnu seulement si le commentaire ne contient que ce mot (« c'est de l'IA ? » ne déclenche rien)
    "message": "Salut 👋 Merci pour ton commentaire !\n\nLes prompts et le sujet IA arrivent très bientôt 👀\n\n"
               "⚠️ Il faut obligatoirement être abonné à @situation.douteuse pour recevoir la suite. Abonne-toi si ce n'est pas déjà fait 😉\n\n🤖 Message automatique",
    "reponses": ["Je t'ai envoyé un message privé 👀", "C'est parti, regarde tes messages privés 📩", "Regarde tes DM (ou tes demandes de messages) 😉"],
    "max_par_passage": 10,
}


class ApiError(Exception):
    def __init__(self, code, sub, msg): super().__init__(f"code {code}/{sub} : {msg}"); self.code = code


def call(method, path, token, params=None, body=None):
    url = path if path.startswith("https://") else f"{API}/{path}"
    if params: url += "?" + urllib.parse.urlencode(params)
    h = {"Authorization": f"Bearer {token}"}; data = None
    if body is not None: data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h, method=method), timeout=40) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try: err = json.loads(e.read()).get("error", {})
        except ValueError: err = {}
        raise ApiError(err.get("code", e.code), err.get("error_subcode"), err.get("message", f"HTTP {e.code}")) from None


def norm(t):
    t = unicodedata.normalize("NFD", t.upper()).encode("ascii", "ignore").decode()
    return re.findall(r"[A-Z0-9]+", t)


def keyword(text, conf):
    words = norm(re.sub(r"@[\w.]+", " ", text))
    for k in conf["mots"]:
        if k in words or k + "S" in words: return k
    for k in conf["mots_seuls"]:
        if words and set(words) == {k}: return k
    return None


def ts(s): return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def write(path, obj):
    tmp = path.with_suffix(".tmp")
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def conf_load():
    BOT.mkdir(mode=0o700, exist_ok=True)
    if not CONF.exists():
        write(CONF, DEFAUT | {"depuis": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")})
    return DEFAUT | json.load(open(CONF))


def new_comments(env, since):
    """Commentaires (hors réponses) postérieurs à `since`, sur les 50 dernières publications."""
    tok = env["IG_TOKEN"]
    medias = call("GET", f"{env['IG_USER_ID']}/media", tok, {"fields": "id,comments_count", "limit": 50}).get("data", [])
    for m in medias:
        if not m.get("comments_count"): continue
        page = call("GET", f"{m['id']}/comments", tok, {"fields": "id,text,timestamp,from", "limit": 50})
        for _ in range(20):
            yield from (c for c in page.get("data", []) if ts(c["timestamp"]) >= since)
            nxt = page.get("paging", {}).get("cursors", {}).get("after") if page.get("paging", {}).get("next") else None
            if not nxt: break
            page = call("GET", f"{m['id']}/comments", tok, {"fields": "id,text,timestamp,from", "limit": 50, "after": nxt})


def log(*a): print(*a, flush=True)


def run(dry):
    conf = conf_load()
    if (BOT / "PAUSE").exists(): return log("en pause (bot/PAUSE)")
    env = dict(l.rstrip("\n").split("=", 1) for l in open(ENV) if "=" in l and not l.startswith("#"))
    S = json.load(open(SUIVI)) if SUIVI.exists() else {"commentaires": {}, "personnes": {}}
    # 6,5 jours : marge avant la limite Meta de 7 jours
    since = max(ts(conf["depuis"]), dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=6.5))
    todo = []; seen = 0
    for c in new_comments(env, since):
        seen += 1
        who = (c.get("from") or {}).get("id"); k = keyword(c.get("text", ""), conf)
        if not k or not who or who == env["IG_USER_ID"]: continue
        st = S["commentaires"].get(c["id"], {})
        if st.get("etat") in ("envoye", "en_cours", "abandon") or k in S["personnes"].get(who, []): continue
        todo.append((c, who, k))
    todo.sort(key=lambda x: x[0]["timestamp"])
    log(f"{seen} commentaire(s) depuis {since:%d/%m %H:%M} UTC, {len(todo)} à traiter" + (" (essai, rien n'est envoyé)" if dry else ""))
    if dry:
        for c, _, k in todo: log(f"  [{k}] {c['text'][:80]!r}")
        return
    if not todo: return
    page_tok = call("GET", env["FB_PAGE_ID"], env["IG_TOKEN"], {"fields": "access_token"})["access_token"]
    sent = 0
    for c, who, k in todo:
        if sent >= conf["max_par_passage"]: break
        if k in S["personnes"].get(who, []): continue               # deux commentaires de la même personne dans ce passage
        st = S["commentaires"].setdefault(c["id"], {"essais": 0})
        st.update(etat="en_cours", mot=k, le=dt.datetime.now().isoformat(timespec="seconds")); st["essais"] += 1
        write(SUIVI, S)                                             # noté AVANT l'envoi : jamais de doublon après une coupure
        try:
            call("POST", f"{env['IG_USER_ID']}/messages", page_tok, body={"recipient": {"comment_id": c["id"]}, "message": {"text": conf["message"]}})
        except ApiError as e:                                       # refus net de Meta : rien n'est parti, on peut réessayer
            bloque = e.code in (3, 4, 10, 17, 32, 190, 200, 230, 613)  # droits, jeton ou quota : problème global, pas ce commentaire
            if bloque: st["essais"] -= 1
            st.update(etat="abandon" if st["essais"] >= 3 else "echec", erreur=str(e)[:300]); write(SUIVI, S)
            log("✗ message privé refusé —", e)
            if bloque: sys.exit(1)
            continue
        st["etat"] = "envoye"; S["personnes"].setdefault(who, []).append(k); write(SUIVI, S); sent += 1
        try: call("POST", f"{c['id']}/replies", env["IG_TOKEN"], {"message": random.choice(conf["reponses"])}); st["public"] = True
        except (ApiError, OSError) as e: st["public"] = False; log("⚠ réponse publique refusée —", e)
        write(SUIVI, S); log(f"✓ message envoyé [{k}]"); time.sleep(random.uniform(3, 8))


def selftest():
    for t, w in [("PROMPT", "PROMPT"), ("prompt stp 🙏", "PROMPT"), ("Je veux les prompts !", "PROMPT"), ("@ami.prompt regarde", None), ("IA", "IA"), ("ia 🔥", "IA"),
                 ("c'est de l'IA ?", None), ("encore une vidéo IA nulle", None), ("promptement", None), ("", None), ("🔥🔥", None)]:
        assert keyword(t, DEFAUT) == w, (t, w)
    log("détection OK")


if __name__ == "__main__":
    act = sys.argv[1] if len(sys.argv) > 1 else ""
    if act == "selftest": selftest()
    elif act == "status":
        S = json.load(open(SUIVI)) if SUIVI.exists() else {"commentaires": {}}
        n = {}; [n.__setitem__(x["etat"], n.get(x["etat"], 0) + 1) for x in S["commentaires"].values()]; log(n or "aucun message envoyé pour l'instant")
    elif act == "run":
        BOT.mkdir(mode=0o700, exist_ok=True); lk = open(BOT / ".lock", "w")
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: sys.exit("déjà en cours")
        try: run("--dry" in sys.argv)
        except (ApiError, OSError) as e: sys.exit(f"erreur : {e}")
    else: sys.exit(__doc__)
