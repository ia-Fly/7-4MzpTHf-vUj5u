#!/usr/bin/env python3
"""TikTok (API officielle, Login Kit + Content Posting API) pour @situation.douteus.

Secrets : ~/.config/tiktok-api.env (600) — TT_CLIENT_KEY, TT_CLIENT_SECRET, TT_REDIRECT, puis TT_ACCESS, TT_REFRESH,
TT_ACCESS_EXP, TT_OPEN_ID écrits par `auth`. Aucun jeton n'est affiché.

  python3 tools/tiktok_api.py auth            affiche l'adresse de connexion ; colle ensuite (dans le terminal) l'adresse
                                              de la page callback après avoir autorisé -> jetons enregistrés
  python3 tools/tiktok_api.py me              compte connecté (renouvelle le jeton d'accès s'il expire bientôt)
  python3 tools/tiktok_api.py inbox VIDEO.mp4 envoie la vidéo en BROUILLON dans la boîte TikTok (scope video.upload) ;
                                              le créateur la publie depuis l'app (notification)
  python3 tools/tiktok_api.py status PUBLISH_ID
Jeton d'accès : 24 h, renouvelé automatiquement grâce au jeton de renouvellement (365 jours).
"""
import json, os, secrets, sys, time, urllib.error, urllib.parse, urllib.request

ENV = os.path.expanduser("~/.config/tiktok-api.env")
API = "https://open.tiktokapis.com/v2"
SCOPES = "user.info.basic,video.upload"


def load():
    env = {}
    if os.path.exists(ENV):
        for line in open(ENV):
            if "=" in line and not line.startswith("#"):
                k, v = line.rstrip("\n").split("=", 1); env[k] = v
    for k in ("TT_CLIENT_KEY", "TT_CLIENT_SECRET", "TT_REDIRECT"):
        if not env.get(k): sys.exit(f"{k} manquant dans {ENV}")
    return env


def save(env):
    tmp = ENV + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        for k, v in env.items(): f.write(f"{k}={v}\n")
    os.replace(tmp, ENV)


def req(method, url, data=None, headers=None, form=False, raw=None, timeout=120):
    h = dict(headers or {})
    body = raw
    if data is not None:
        if form:
            body = urllib.parse.urlencode(data).encode(); h["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            body = json.dumps(data).encode(); h["Content-Type"] = "application/json; charset=UTF-8"
    r = urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            t = resp.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        t = e.read().decode(errors="replace")
        try: j = json.loads(t)
        except Exception: sys.exit(f"HTTP {e.code} : {t[:300]}")
        err = j.get("error") if isinstance(j.get("error"), dict) else j
        sys.exit(f"HTTP {e.code} : {err.get('code') or err.get('error')} — {err.get('message') or err.get('error_description')}")


def token_call(env, data):
    j = req("POST", f"{API}/oauth/token/", dict(data, client_key=env["TT_CLIENT_KEY"], client_secret=env["TT_CLIENT_SECRET"]), form=True)
    if "access_token" not in j: sys.exit(f"refus de TikTok : {j.get('error')} — {j.get('error_description')}")
    env.update(TT_ACCESS=j["access_token"], TT_REFRESH=j["refresh_token"], TT_OPEN_ID=j.get("open_id", env.get("TT_OPEN_ID", "")),
               TT_ACCESS_EXP=str(int(time.time()) + int(j["expires_in"])),
               TT_REFRESH_EXP=str(int(time.time()) + int(j.get("refresh_expires_in", 0))), TT_SCOPE=j.get("scope", ""))
    save(env)


def access(env):
    if not env.get("TT_REFRESH"): sys.exit("pas encore connecté : lance `tiktok_api.py auth`")
    if int(env.get("TT_ACCESS_EXP", 0)) - time.time() < 3600:
        token_call(env, {"grant_type": "refresh_token", "refresh_token": env["TT_REFRESH"]})
    return env["TT_ACCESS"]


def auth(env):
    state = secrets.token_urlsafe(16)
    url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
        "client_key": env["TT_CLIENT_KEY"], "scope": SCOPES, "response_type": "code",
        "redirect_uri": env["TT_REDIRECT"], "state": state})
    print("1) Ouvre cette adresse (connecté à @situation.douteus) et autorise :\n\n" + url + "\n")
    back = input("2) Colle ici l'adresse complète de la page « Connexion TikTok » : ").strip()
    q = urllib.parse.parse_qs(urllib.parse.urlparse(back).query)
    if q.get("state", [""])[0] != state: sys.exit("state différent : recommence (adresse d'une autre tentative ?)")
    if "code" not in q: sys.exit(f"pas de code : {q.get('error_description') or q.get('error')}")
    token_call(env, {"grant_type": "authorization_code", "code": q["code"][0], "redirect_uri": env["TT_REDIRECT"]})
    print("connecté ✓ — scopes :", env.get("TT_SCOPE")); me(env)


def me(env):
    j = req("GET", f"{API}/user/info/?fields=open_id,display_name", headers={"Authorization": f"Bearer {access(env)}"})
    u = j.get("data", {}).get("user", {})
    print(f"compte : {u.get('display_name')} | jeton valable jusqu'au {time.strftime('%d/%m %H:%M', time.localtime(int(env['TT_ACCESS_EXP'])))}"
          f" | renouvellement jusqu'au {time.strftime('%d/%m/%Y', time.localtime(int(env.get('TT_REFRESH_EXP', 0))))}")


def inbox(env, video):
    size = os.path.getsize(video)
    if size > 64 * 1024 * 1024: sys.exit("vidéo > 64 Mo : découpage en morceaux non géré")
    tok = access(env)
    j = req("POST", f"{API}/post/publish/inbox/video/init/",
            {"source_info": {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}},
            headers={"Authorization": f"Bearer {tok}"})
    if j.get("error", {}).get("code", "ok") != "ok": sys.exit(f"init refusé : {j['error']}")
    pid, up = j["data"]["publish_id"], j["data"]["upload_url"]
    with open(video, "rb") as f: blob = f.read()
    req("PUT", up, raw=blob, headers={"Content-Type": "video/mp4", "Content-Length": str(size),
                                      "Content-Range": f"bytes 0-{size - 1}/{size}"}, timeout=600)
    print("envoyé :", pid)
    for _ in range(60):
        s = status(env, pid, quiet=True)
        if s in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"): print("dans la boîte TikTok ✓ (", s, ")"); return pid
        if s == "FAILED": sys.exit("TikTok a refusé la vidéo (voir status)")
        time.sleep(5)
    print("toujours en traitement, publish_id", pid); return pid


def status(env, pid, quiet=False):
    j = req("POST", f"{API}/post/publish/status/fetch/", {"publish_id": pid}, headers={"Authorization": f"Bearer {access(env)}"})
    d = j.get("data", {})
    if not quiet: print(json.dumps(d, ensure_ascii=False))
    return d.get("status")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("auth", "me", "inbox", "status"): sys.exit(__doc__)
    env = load()
    {"auth": lambda: auth(env), "me": lambda: me(env),
     "inbox": lambda: inbox(env, a[1]), "status": lambda: status(env, a[1])}[a[0]]()
