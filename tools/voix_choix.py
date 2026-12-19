#!/usr/bin/env python3
"""Choix automatique de la voix (homme | femme) selon le sujet d'un épisode (Matis, 19/12/2026). Aucune IA, toujours le même résultat.

  python3 tools/voix_choix.py EPISODE.json [...]    affiche la voix choisie et pourquoi

Ordre : champ « voix » écrit dans l'épisode > mots du thème et du titre > catégorie.
  femme : ton complice et rassurant (couple, enfants, santé, maison, cuisine, objets du quotidien)
  homme : ton d'alerte et d'énergie (route, danger, secours, travail)
"""
import json, re, sys, unicodedata

VOIX = ("homme", "femme")
CATEGORIE = {"famille": "femme", "psycho": "femme", "quotidien": "femme", "objet": "femme", "voiture": "homme", "metiers": "homme", "probleme": "homme"}
MOTS = [                                # premier motif trouvé dans thème + titre (sans accents) ; avant la catégorie
    ("femme", r"couple|amour|bebe|enfant|grossesse|sommeil|dormir|peau|ongulaire|cosmetique|maquillage|cheveux|aide a domicile|infirmier|creche"),
    ("homme", r"incendie|feu d|fumee|secours|defibrillateur|pompier|danger|arnaque|fraude|argent|banque|voiture|autoroute|pneu|volant|moto|chantier|outil"),
]


def sans_accents(t):
    return unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()


def choisir(ep):
    """-> (voix, raison)"""
    if ep.get("voix"):
        if ep["voix"] not in VOIX: raise ValueError(f"voix inconnue : {ep['voix']}")
        return ep["voix"], "écrite dans l'épisode"
    t = sans_accents(f"{ep.get('theme', '')} {ep.get('titre', '')}")
    for v, motif in MOTS:
        if m := re.search(r"\b(" + motif + ")", t): return v, f"sujet « {m.group(1)} »"
    c = ep.get("categorie")
    return CATEGORIE.get(c, "homme"), f"catégorie {c}"


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    for p in sys.argv[1:]:
        e = json.load(open(p)); v, r = choisir(e); print(f"{v:6s} {r:28s} {e.get('titre', p)}")
