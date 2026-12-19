#!/usr/bin/env python3
"""Calendrier des 30 prochains jours, toutes séries (lecture seule) : date, sujet, accroche, appel à l'action, statut et script.
  python3 tools/calendrier.py      version texte ; la version web est sur la page d'aperçu (/calendrier), recalculée à chaque visite.
L'ordre des fun facts suit la règle de auto_run.py (rotation des catégories, meilleur potentiel d'abord) : il peut bouger si la file change."""
import datetime as dt, html, json, re
from pathlib import Path
from zoneinfo import ZoneInfo
REPO = Path(__file__).resolve().parents[1]; FF = REPO / "formats/funfacts"; PARIS = ZoneInfo("Europe/Paris")
CATS = ["objet", "quotidien", "voiture", "famille", "probleme", "metiers"]          # même ordre que auto_run.py
JOURS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
SERIES = {"funfacts": "Fun fact", "schema": "Schéma", "pixel": "8-bit"}
lit = lambda p: json.load(open(p))


def fiche(e, serie, statut):
    if serie == "funfacts": hook, script = re.split(r"(?<=[.?!])\s", e["script"], maxsplit=1)[0], e["script"]
    else: hook, script = e["titre"], e["reponse"]
    n = lambda s: re.sub(r"[*_]", "", s)
    return {"serie": serie, "titre": e["titre"], "hook": n(hook), "script": n(script), "cta": "Abonne-toi" if serie == "funfacts" else "Réponds en commentaire", "statut": statut}


def suite_funfacts(S):
    pret = S.get("funfacts_auto", {}).get("pret", []); out = [fiche(lit(FF / f"ep{x['ep']}/episode.json"), "funfacts", "Prête") for x in pret]
    pub = sorted((lit(p) for p in (FF / "file/publies").glob("*.json")), key=lambda e: e.get("publie_le", ""))
    last = pret[-1]["categorie"] if pret else pub[-1].get("categorie") if pub else None
    F = [lit(p) for p in sorted((FF / "file").glob("*.json"))]
    while F:
        i = CATS.index(last) + 1 if last in CATS else 0
        for c in CATS[i:] + CATS[:i]:
            if m := [e for e in F if e.get("categorie") == c]: e = max(m, key=lambda e: e.get("potentiel", 0)); break
        else: e = F[0]
        F.remove(e); last = e.get("categorie"); out.append(fiche(e, "funfacts", "Écrite"))
    return out


def calendrier(jours=30, now=None):
    now = now or dt.datetime.now(PARIS); S = lit(REPO / "state.json"); H = S.get("history", []); L = []
    stock = {"funfacts": suite_funfacts(S)}
    for s in ("schema", "pixel"): stock[s] = [fiche(lit(REPO / "formats" / s / x["ep"] / "episode.json"), s, "Prête") for x in S.get(f"{s}_auto", {}).get("pret", [])]
    prend = lambda s: stock[s].pop(0) if stock[s] else {"serie": s, "titre": "Sujet à venir", "hook": "", "script": "", "cta": "", "statut": "À écrire"}
    for h in H:
        if h.get("auto") and h.get("network") == "instagram" and h["date"] == now.date().isoformat():
            s = {"schema-auto": "schema", "pixel-auto": "pixel"}.get(h.get("format"), "funfacts"); p = FF / f"ep{h['ep']}" if s == "funfacts" else REPO / "formats" / s / h["ep"]
            L.append({**fiche(lit(p / "episode.json"), s, "Publiée"), "date": now.date(), "heure": h["time"][:5].replace(":", " h "), "url": h.get("url")})
    A, B = S.get("schema_auto", {}), S.get("pixel_auto", {})
    D = [dt.date.fromisoformat(h["date"]) for h in H if h.get("format") == "schema-auto"]
    prochain = max([dt.date.fromisoformat(A.get("debut", "2026-12-31")), *[d + dt.timedelta(days=2) for d in D[-1:]]])
    for k in range(jours):
        j = now.date() + dt.timedelta(days=k); passe = lambda h: k == 0 and now.hour >= h
        if not passe(9): L.append({**prend("funfacts"), "date": j, "heure": "9 h"})
        if not passe(16):
            if j.weekday() == B.get("jour", 1) and j >= dt.date.fromisoformat(B.get("debut", "2027-01-05")): L.append({**prend("pixel"), "date": j, "heure": "16 h"})
            elif j >= prochain: L.append({**prend("schema"), "date": j, "heure": "16 h"}); prochain = j + dt.timedelta(days=2)
        if not passe(19): L.append({**prend("funfacts"), "date": j, "heure": "19 h"})
    return L


def page():
    L = calendrier(); e = html.escape; n = lambda s: sum(x["statut"] == s for x in L); o = []; jour = None
    for x in L:
        if x["date"] != jour: jour = x["date"]; o.append(f'<h2>{JOURS[jour.weekday()]} {jour:%d/%m}</h2>')
        corps = f'<p><b>Accroche</b> {e(x["hook"])}</p><p><b>Script</b> {e(x["script"])}</p><p><b>Appel</b> {e(x["cta"])}</p>' if x["script"] else "<p>Écrit automatiquement quand le stock baisse.</p>"
        lien = f'<p><a href="{e(x["url"])}">Voir sur Instagram</a></p>' if x.get("url") else ""
        o.append(f'<details class="{x["serie"]}"><summary><span class=q>{x["heure"]}</span><span class=t>{e(x["titre"])}<small>{SERIES[x["serie"]]}</small></span><span class="s {"abcd"[["Publiée", "Prête", "Écrite", "À écrire"].index(x["statut"])]}">{x["statut"]}</span></summary>{corps}{lien}</details>')
    css = ("body{background:#111;color:#eee;font:16px/1.4 sans-serif;max-width:640px;margin:auto;padding:16px}a{color:#5df2b0}h1{margin:12px 0 4px}h2{font-size:15px;color:#aaa;margin:22px 0 6px}"
           "details{background:#1c1c1c;border-left:4px solid #666;border-radius:6px;margin:6px 0;padding:10px 12px}details.funfacts{border-color:#ff4b2b}details.schema{border-color:#6c9bff}details.pixel{border-color:#b184f0}"
           "summary{display:flex;gap:10px;align-items:center;cursor:pointer;list-style:none}summary::-webkit-details-marker{display:none}.q{color:#aaa;min-width:42px;white-space:nowrap}.t{flex:1}small{display:block;color:#999}"
           ".s{font-size:13px;padding:3px 9px;border-radius:99px;white-space:nowrap}.a{background:#5df2b0;color:#111}.b{background:#1e4d3a;color:#9df7cf}.c{background:#26375c;color:#b9ceff}.d{background:#333;color:#bbb}p b{color:#aaa;font-weight:normal;display:block;font-size:13px}")
    return (f'<!doctype html><html lang=fr><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Calendrier 30 jours</title><style>{css}</style>'
            f'<a href="/">← Vidéos</a><h1>Calendrier 30 jours</h1><p>{n("Prête")} prêtes, {n("Écrite")} écrites, {n("À écrire")} à écrire. Touche une ligne pour lire le script.</p>' + "".join(o)).encode()


if __name__ == "__main__":
    for x in calendrier(): print(f"{JOURS[x['date'].weekday()]} {x['date']:%d/%m} {x['heure']:>7} | {SERIES[x['serie']]:8} | {x['statut']:8} | {x['titre']}")
