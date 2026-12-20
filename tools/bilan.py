#!/usr/bin/env python3
"""Bilan de la semaine des fun facts (lecture seule, aucune IA) : Instagram, TikTok et YouTube.

  python3 tools/bilan.py              écrit ~/studio-local/stats/bilans/AAAA-MM-JJ.md et l'affiche (timer funfacts-bilan, dimanche 18 h)
  python3 tools/bilan.py --consigne   conclusions fiables seulement, ajoutées à la consigne de recharge (refill.sh)

Compare voix, créneau, catégorie, accroche et montage sur les Reels de plus de 48 h sortis depuis DEPUIS (nouvelle formule). Une différence n'est
annoncée qu'avec au moins MINI vidéos de chaque côté ET un écart d'au moins ECART points de départs avant 3 s ; même alors, c'est
une tendance, pas une preuve. Rien n'est écrit dans le dépôt (il est public).
"""
import datetime as dt, json, statistics as st, sys
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ig_stats, zernio  # noqa: E402

STUDIO = Path.home() / "studio-local"
FF = ig_stats.REPO / "formats/funfacts"
PARIS = ZoneInfo("Europe/Paris")
DEPUIS = dt.datetime(2026, 12, 19, 19, 0, tzinfo=PARIS)      # nouvelles voix, 2 par jour
MINI, ECART, MUR = 8, 5, dt.timedelta(hours=48)


def categories():
    C = {}
    for p in [*FF.glob("file/publies/*.json"), *FF.glob("ep*/episode.json")]:
        try: e = json.load(open(p)); C[e["id"]] = e.get("categorie")
        except (ValueError, KeyError): pass
    return C


def gabarits():
    """Type d'accroche par sujet : chez-toi, un-bon, rappel, ou « libre »."""
    G = {}
    for p in [*FF.glob("file/publies/*.json"), *FF.glob("ep*/episode.json")]:
        try: e = json.load(open(p)); G[e["id"]] = e.get("gabarit") or "libre"
        except (ValueError, KeyError): pass
    return G


def montages():
    """Habillage par sujet (tools/montage.py)."""
    M = {}
    for p in [*FF.glob("file/publies/*.json"), *FF.glob("ep*/episode.json")]:
        try: e = json.load(open(p)); M[e["id"]] = e.get("montage") or "nuit"
        except (ValueError, KeyError): pass
    return M


def med(L, k):
    v = [x[k] for x in L if x.get(k) is not None]
    return st.median(v) if v else 0


def reels():
    C, A, M, R = categories(), gabarits(), montages(), []
    for x in ig_stats.fetch():
        t = dt.datetime.strptime(x["le"], "%Y-%m-%dT%H:%M:%S%z").astimezone(PARIS)
        x.update(t=t, categorie=C.get(x["sujet"]), gabarit=A.get(x["sujet"]), montage=M.get(x["sujet"]), creneau="matin" if t.hour < 14 else "soir")
        R.append(x)
    return R


def ailleurs(reseau):
    """Vues des vidéos envoyées sur TikTok ou YouTube, par sujet."""
    f = STUDIO / reseau / "etat.json"
    V = json.load(open(f))["videos"] if f.exists() else {}
    ids = {v["post_id"]: (k, v["compte"]) for k, v in V.items() if v.get("post_id") and not str(v["ep"]).startswith(("s", "p"))}
    out = {}
    for c in {c for _, c in ids.values()}:
        cur = None
        while True:
            r = zernio.appel("GET", "/metrics/posts", params={"accountId": c, **({"cursor": cur} if cur else {})})
            for p in r["data"]:
                if p.get("postId") in ids: out[ids[p["postId"]][0]] = p.get("metrics") or {}
            cur = r["pagination"].get("nextCursor")
            if not cur: break
    return len(ids), out


def compare(R, cle):
    """(lignes du tableau, conclusion fiable ou None)"""
    G = {}
    for x in R:
        if x.get(cle): G.setdefault(x[cle], []).append(x)
    L = sorted(G.items(), key=lambda g: med(g[1], "skip"))
    lignes = [f"- {n} : {len(g)} vidéo{'s' if len(g) > 1 else ''}, {med(g, 'skip'):.0f} % partis avant 3 s, {med(g, 'vues'):.0f} vues" for n, g in L]
    S = [(n, g) for n, g in L if len(g) >= MINI]
    if len(S) < 2 or med(S[-1][1], "skip") - med(S[0][1], "skip") < ECART: return lignes, None, len(S) >= 2
    (a, ga), (b, gb) = S[0], S[-1]
    return lignes, f"« {a} » retient mieux que « {b} » ({med(ga, 'skip'):.0f} % de départs contre {med(gb, 'skip'):.0f} %)", True


def main():
    now = dt.datetime.now(PARIS); tous = reels()
    autres = {n: [x for x in tous if x["format"] == f and x["skip"] and now - x["t"] > MUR] for n, f in (("Schémas animés", "schema-auto"), ("8-bit", "pixel-auto"))}
    tous = [x for x in tous if x["format"] not in ("schema-auto", "pixel-auto")]   # séries à part : ne faussent pas la comparaison des fun facts
    R = [x for x in tous if x["t"] >= DEPUIS and now - x["t"] > MUR and x["skip"]]
    C = {t: compare(R, k) for t, k in (("Voix", "voix"), ("Créneau", "creneau"), ("Catégorie", "categorie"), ("Accroche", "gabarit"), ("Montage", "montage"))}
    if "--consigne" in sys.argv:
        for t, (_, c, _) in C.items():
            if c and t == "Catégorie": print(f"- {t} : {c}. Penche vers la première, sans abandonner les autres.")
        return
    sem = [x for x in R if now - x["t"] <= dt.timedelta(days=7) + MUR]
    av = [x for x in tous if x["skip"] and dt.timedelta(days=7) + MUR < now - x["t"] <= dt.timedelta(days=14) + MUR]
    o = [f"# Bilan du {now:%d/%m/%Y}", "", "## Instagram, 7 derniers jours mesurables"]
    if sem:
        o.append(f"- {len(sem)} vidéos, {med(sem, 'vues'):.0f} vues (médiane), {med(sem, 'skip'):.0f} % partis avant 3 s (objectif : moins de 40 %)")
        if av: o.append(f"- Semaine d'avant : {len(av)} vidéos, {med(av, 'vues'):.0f} vues, {med(av, 'skip'):.0f} % partis avant 3 s")
        T = sorted(sem, key=lambda x: x["skip"])
        for nom, g in (("Les plus retenues", T[:3]), ("Les moins retenues", T[3:][-3:][::-1])):
            if g: o += ["", f"**{nom}**"] + [f"- {x['titre']} : {x['skip']:.0f} % partis, {x['vues']} vues, {x['partages']} partages" for x in g]
    else: o.append("- Pas encore de vidéo de plus de 48 h avec la nouvelle formule.")
    for t, (l, c, assez) in C.items():
        if l: o += ["", f"## {t}"] + l + ["", "→ " + (f"Tendance : {c}." if c else "Pas de vraie différence." if assez else f"Trop tôt pour conclure ({MINI} vidéos minimum de chaque côté).")]
        if l and t == "Voix": o.append("(La voix est choisie selon le sujet : l'écart peut venir du sujet, pas de la voix.)")
    for n, g in autres.items():
        if g: o += ["", f"## {n}", f"- {len(g)} vidéo(s) depuis le début, {med(g, 'vues'):.0f} vues (médiane), {med(g, 'skip'):.0f} % partis avant 3 s"]
    o += ["", "## Autres réseaux"]
    for r in ("tiktok", "youtube"):
        nom = {"tiktok": "TikTok", "youtube": "YouTube"}[r]
        try:
            n, V = ailleurs(r); L = [{"v": m.get("views") or 0} for m in V.values()]
            o.append(f"- {nom} : {n} envoyée{'s' if n > 1 else ''}" + (f", {med(L, 'v'):.0f} vues (médiane sur {len(L)} mesurées)" if L else ", pas encore de vues mesurées"))
        except (zernio.Erreur, KeyError, OSError) as e: o.append(f"- {nom} : statistiques indisponibles ({e})")
    txt = "\n".join(o) + "\n"
    f = STUDIO / "stats/bilans" / f"{now:%Y-%m-%d}.md"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(txt); print(txt)


if __name__ == "__main__":
    main()
