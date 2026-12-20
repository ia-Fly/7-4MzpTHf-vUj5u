#!/usr/bin/env python3
"""Choix du montage d'un fun fact (Matis, 20/12/2026 : « toujours le même montage »). Aucune IA : le montage le moins récemment utilisé passe.

  python3 tools/montage.py      montages des derniers épisodes et prochain prévu

  nuit     fond noir, personnage, lampe (style d'origine)        papier   cahier clair, sous-titres en haut, titre et cartes en bas
  plan     dessin technique bleu, objet seul en très grand       affiche  texte géant, le fond change de couleur à chaque phrase
  bd       bande dessinée jaune à pois, bulles, cadre qui bascule
En plus, d'une vidéo à l'autre (numéro d'épisode) : tête du personnage, côté où il se tient, couleur de l'affiche.
Forcer : champ « montage » du scénario. Habillage : formats/funfacts/engine/montages.css ; mise en page : MONTAGES dans scene.js.
"""
import json, re
from pathlib import Path

FF = Path(__file__).resolve().parents[1] / "formats/funfacts"
MONTAGES = ["affiche", "papier", "bd", "nuit", "plan"]


def recents():
    """Montages des épisodes existants, du plus ancien au plus récent (sans champ : « nuit »)."""
    D = sorted((int(m.group(1)), d) for d in FF.glob("ep*") if (m := re.fullmatch(r"ep(\d+)", d.name)) and (d / "episode.json").exists())
    return [json.load(open(d / "episode.json")).get("montage", "nuit") for _, d in D]


def choisir(ep, passe):
    if ep.get("montage") in MONTAGES: return ep["montage"]
    ok = [m for m in MONTAGES if m != "affiche"] if ep.get("eclate") else MONTAGES      # la vue éclatée a besoin de toute la place
    age = lambda m: passe[::-1].index(m) if m in passe else 10 ** 6
    return max(ok, key=age)                                                          # ex æquo : ordre de la liste


if __name__ == "__main__":
    p = recents(); print("derniers :", ", ".join(p[-8:])); print("prochain :", choisir({}, p))
