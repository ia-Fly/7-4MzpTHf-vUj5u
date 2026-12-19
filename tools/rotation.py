"""Choix du prochain fun fact (auto_run.py et calendrier.py). Depuis le 30/12/2026 : 1 sur 3 en « psycho » (couple, psychologie, cerveau, argent),
les autres catégories tournent entre elles. Avant cette date, « psycho » compte comme « famille » : rien ne change pendant la comparaison.
Revenir en arrière : repousser DEBUT_PSYCHO."""
import datetime as dt

CATS = ["objet", "quotidien", "voiture", "famille", "probleme", "metiers"]
DEBUT_PSYCHO = dt.date(2026, 12, 30)
UN_SUR = 3


def jour_sortie(now, devant):
    """Jour de publication estimé (9 h et 19 h) d'une vidéo qui a `devant` vidéos avant elle."""
    j, h = now.date(), [x for x in (9, 19) if now.hour < x]
    while len(h) <= devant:
        j += dt.timedelta(days=1); h += [9, 19]
    return j


def choisir(items, passe, jour):
    """items : scénarios de la file (dict, triés par nom) ; passe : catégories déjà sorties ou prêtes, de la plus ancienne à la plus récente."""
    if not items: return None
    apres = jour >= DEBUT_PSYCHO
    vue = (lambda c: c) if apres else (lambda c: "famille" if c == "psycho" else c)
    fort = lambda c: max([e for e in items if vue(e.get("categorie")) == c], key=lambda e: e.get("potentiel", 0), default=None)
    if apres and "psycho" not in passe[-(UN_SUR - 1):] and (e := fort("psycho")): return e
    autres = [c for c in map(vue, passe) if c in CATS] if apres else [vue(c) for c in passe[-1:]]
    last = autres[-1] if autres else None
    i = CATS.index(last) + 1 if last in CATS else 0
    return next((e for c in CATS[i:] + CATS[:i] if (e := fort(c))), items[0])
