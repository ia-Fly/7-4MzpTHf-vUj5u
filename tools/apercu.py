#!/usr/bin/env python3
"""Page privée : les vidéos prêtes, avant publication (ordre, heure prévue, description). Lecture seule, mise à jour à chaque visite.

  python3 tools/apercu.py ADRESSE PORT     (service systemd user : apercu-videos.service, adresse Tailscale uniquement)

Sert seulement final.mp4 / couverture.jpg des épisodes prêts les essais de voix ~/studio-local/voix/ecoute/*.mp3
et les essais vidéo ~/studio-local/essais/a_voir/*.mp4 (+ .jpg du même nom), jamais publiés.
"""
import datetime as dt, html, http.server, json, os, re, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calendrier  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FF = REPO / "formats/funfacts"
ECOUTE = Path.home() / "studio-local/voix/ecoute"
ESSAIS = Path.home() / "studio-local/essais/a_voir"
PARIS = ZoneInfo("Europe/Paris")
CRENEAUX = (9, 19)
BILANS = Path.home() / "studio-local/stats/bilans"
CSS = ("body{background:#111;color:#eee;font:16px sans-serif;max-width:480px;margin:auto;padding:16px}video,audio{width:100%;border-radius:8px}"
       "p{white-space:pre-line}a{color:#5df2b0}h2{margin:40px 0 4px}.h{color:#ff6b4b;margin:0 0 10px}")


def etat():
    return json.load(open(REPO / "state.json"))


def heures(n):
    """Heures prévues des n prochaines publications : la première est lue dans le minuteur, les autres sont des créneaux."""
    r = subprocess.run(["systemctl", "--user", "show", "funfacts-publish.timer", "-p", "NextElapseUSecRealtime", "--value"],
                       capture_output=True, text=True).stdout
    m = re.search(r"(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d)", r)
    if not m: return ["publication automatique éteinte"] * n
    t = dt.datetime(*map(int, m.groups()), tzinfo=PARIS)
    out, c = [f"{t:%d/%m} vers {t:%Hh%M}"], t.replace(minute=0)
    while len(out) < n:
        c += dt.timedelta(hours=1)
        if c.hour in CRENEAUX and c - t > dt.timedelta(hours=2): out.append(f"{c:%d/%m} entre {c.hour}h et {c.hour + 1}h")
    return out[:n]


def page():
    S = etat(); P = S["funfacts_auto"]["pret"]; o = []
    E = sorted(ESSAIS.glob("*.mp4"), key=lambda f: -f.stat().st_mtime)
    if E: o.append("<h2>Essais vidéo</h2><p class=h>Pour test seulement : pas dans la file de publication</p>")
    for f in E:
        n = html.escape(f.stem)
        o.append(f'<p>{n.replace("_", " ")}</p><video controls loop playsinline preload=none poster="/essai/{n}.jpg" src="/essai/{n}.mp4"></video>'
                 f'<p><a href="/essai/{n}.mp4" download>Télécharger</a></p>')
    for x, h in zip(P, heures(len(P))):
        e = x["ep"]; j = json.load(open(FF / f"ep{e}/episode.json"))
        cap = f"{j['legende'].strip()}\n\nSource : {j['source_nom']}"
        o.append(f'<h2>Ép. {e} · {html.escape(j["titre"])}</h2><p class=h>Publication : {h}</p><video controls playsinline preload=none '
                 f'poster="/ep{e}.jpg" src="/ep{e}.mp4"></video><p>{html.escape(cap)}</p><a href="/ep{e}.mp4" download>Télécharger</a>')
    for serie, nom, quand in (("schema", "Schémas animés à venir", "Un jour sur deux vers 16 h, sauf le mardi"), ("pixel", "8-bit à venir", "Le mardi vers 16 h")):
        A = S.get(f"{serie}_auto", {}).get("pret", [])
        if A: o.append(f"<h2>{nom}</h2><p class=h>{quand}</p>")
        for x in A:
            e = x["ep"]; j = json.load(open(REPO / "formats" / serie / e / "episode.json"))
            o.append(f'<h2>{e} · {html.escape(j["titre"])}</h2><video controls loop playsinline preload=none poster="/{e}.jpg" src="/{e}.mp4"></video>'
                     f'<p>{html.escape(j["legende"].strip())}\n\nSource : {html.escape(j["source_nom"])}</p><a href="/{e}.mp4" download>Télécharger</a>')
    if not P: o.append("<p>Aucune vidéo prête pour l'instant.</p>")
    V = sorted(ECOUTE.glob("*.mp3"))
    if V: o.append("<h2>Essais de voix</h2>" + "".join(f'<p>{html.escape(f.stem.replace("_", " "))}</p><audio controls preload=none src="/voix/{f.name}"></audio>' for f in V))
    B = sorted(BILANS.glob("*.md"))
    if B: o.append(f'<h2>Bilan de la semaine</h2><p>{html.escape(re.sub(r"[#*]+ ?", "", B[-1].read_text()).strip())}</p>')
    pub = [h for h in S.get("history", []) if h.get("auto") and h.get("url")][-5:][::-1]
    if pub: o.append("<h2>Dernières publiées</h2>" + "".join(f'<p><a href="{html.escape(h["url"])}">Ép. {h["ep"]} · {h["date"]} {h["time"][:5]}</a></p>' for h in pub))
    return (f'<!doctype html><html lang=fr><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">'
            f"<title>Vidéos à venir</title><style>{CSS}</style><h1>Vidéos à venir ({len(P)})</h1><p><a href=\"/calendrier\">Calendrier des 30 prochains jours</a></p>" + "".join(o)).encode()


class H(http.server.BaseHTTPRequestHandler):
    def do_HEAD(self): self.envoi(False)
    def do_GET(self): self.envoi(True)
    def log_message(self, *a): pass

    def envoi(self, corps):
        n = self.path.split("?")[0]
        if n in ("/", "/calendrier"):
            b = page() if n == "/" else calendrier.page(); self.send_response(200)
            for k, v in (("Content-Type", "text/html; charset=utf-8"), ("Content-Length", len(b)), ("Cache-Control", "no-store")): self.send_header(k, str(v))
            self.end_headers()
            if corps: self.wfile.write(b)
            return
        p = None
        if m := re.fullmatch(r"/ep(\d+)\.(mp4|jpg)", n):
            if any(x["ep"] == m[1] for x in etat()["funfacts_auto"]["pret"]):
                p = FF / f"ep{m[1]}/build" / ("final.mp4" if m[2] == "mp4" else "couverture.jpg")
            t = "video/mp4" if m[2] == "mp4" else "image/jpeg"
        elif m := re.fullmatch(r"/([sp]\d+)\.(mp4|jpg)", n):
            serie = "schema" if m[1][0] == "s" else "pixel"
            if any(x["ep"] == m[1] for x in etat().get(f"{serie}_auto", {}).get("pret", [])):
                p = REPO / "formats" / serie / m[1] / "build" / ("final.mp4" if m[2] == "mp4" else "couverture.jpg")
            t = "video/mp4" if m[2] == "mp4" else "image/jpeg"
        elif m := re.fullmatch(r"/voix/([\w-]+\.mp3)", n):
            p, t = ECOUTE / m[1], "audio/mpeg"
        elif m := re.fullmatch(r"/essai/([\w-]+\.(mp4|jpg))", n):
            p, t = ESSAIS / m[1], "video/mp4" if m[2] == "mp4" else "image/jpeg"
        if not p or not p.is_file(): return self.send_error(404)
        size = p.stat().st_size; a, b = 0, size - 1
        r = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if r:
            a = int(r[1]); b = min(int(r[2]), b) if r[2] else b
            if a > b: return self.send_error(416)
        self.send_response(206 if r else 200)
        if r: self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        for k, v in (("Content-Type", t), ("Content-Length", b - a + 1), ("Accept-Ranges", "bytes")): self.send_header(k, str(v))
        self.end_headers()
        if corps:
            with open(p, "rb") as f:
                f.seek(a); reste = b - a + 1
                try:
                    while reste > 0 and (x := f.read(min(65536, reste))): self.wfile.write(x); reste -= len(x)
                except (BrokenPipeError, ConnectionResetError): pass


if __name__ == "__main__":
    http.server.ThreadingHTTPServer((sys.argv[1], int(sys.argv[2])), H).serve_forever()
