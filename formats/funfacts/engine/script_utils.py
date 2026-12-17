"""Découpage commun du script : phrases (pour la voix) et mots avec leur couleur (pour les sous-titres).

Balisage dans episode.json > script :  *mot rouge*   _mot menthe_   (peut couvrir plusieurs mots).
"""
import re

SPLIT = re.compile(r"(?<=[.?!])\s+")


def clean(script):
    return re.sub(r"[*_]", "", script).strip()


def phrases_of(script):
    return [p.strip() for p in SPLIT.split(clean(script)) if p.strip()]


def tokens(script):
    """Liste de mots : {w (texte affiché, ponctuation collée), c ('' | 'r' | 'g'), phrase}."""
    out, color, phrase = [], "", 0
    for tok in re.findall(r"\S+", script.strip()):
        w, c = "", None
        for ch in tok:
            if ch == "*":
                color = "" if color == "r" else "r"
            elif ch == "_":
                color = "" if color == "g" else "g"
            else:
                if c is None and ch.isalnum():
                    c = color
                w += ch
        if not w:
            continue
        if c is None and out:            # ponctuation seule (« ? », « : ») -> collée au mot précédent
            out[-1]["w"] += " " + w
            if re.search(r"[.?!]$", w):
                phrase += 1
            continue
        out.append({"w": w, "c": c or "", "phrase": phrase})
        if re.search(r"[.?!]$", w):
            phrase += 1
    return out
