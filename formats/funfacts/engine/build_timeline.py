#!/usr/bin/env python3
"""episode.json + timing.json  ->  timeline.json (tout ce que scene.js doit dessiner, déjà calé dans le temps).

  build_timeline.py EPISODE.json TIMING.json TIMELINE.json

Règles automatiques :
  - durée vidéo = fin de la parole + 0,55 s ; les 0,25 dernières secondes = image 0 (boucle parfaite) ;
  - sous-titres : groupes de mots ≤ 18 caractères, coupés de préférence à la ponctuation, jamais à cheval sur 2 phrases ;
  - une seule carte à la fois (une carte se ferme avant l'entrée de la suivante) ;
  - carte d'abonnement sur la phrase qui contient « abonne-toi », fermée avant la relance ;
  - jauge HUD remise à l'état initial pendant la dernière phrase (relance) ;
  - un plan caméra par phrase, retour au cadrage initial pendant la relance.
"""
import json, re, sys, unicodedata

LOOP_T = 0.25
TAIL = 0.55
CAP_MAX = 17          # longueur idéale d'une ligne de sous-titre
CAP_HARD = 22         # jamais plus (sauf mot unique)
WEAK = set("le la les l de du des d un une ta tes ton ma mes mon sa ses son ce cet cette et ou à a au aux pour par que qui qu "
           "ne n tu te t je j il elle on en y se s sur dans avec sans plus très est c leur leurs nos vos notre votre".split())
DIGITS = {"deux": "2", "trois": "3", "quatre": "4", "cinq": "5", "six": "6", "sept": "7", "huit": "8", "neuf": "9",
          "dix": "10", "onze": "11", "douze": "12", "quinze": "15", "vingt": "20", "trente": "30", "quarante": "40",
          "cinquante": "50", "soixante": "60", "cent": "100", "mille": "1000"}
SHOTS = [(540, 900, 1.00), (600, 820, 1.18), (480, 840, 1.14), (560, 870, 1.22), (520, 820, 1.16)]


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in s if not unicodedata.combining(c))).split()


def disp(w):
    """Mot affiché : nombres en chiffres (sauf un/une), majuscules gérées en CSS."""
    m = re.match(r"^([A-Za-zÀ-ÿ]+)(.*)$", w)
    if m and m.group(1).lower() in DIGITS:
        return DIGITS[m.group(1).lower()] + m.group(2)
    return w


def main():
    ep = json.load(open(sys.argv[1])); tm = json.load(open(sys.argv[2])); out = sys.argv[3]
    words, ph = tm["mots"], tm["phrases"]
    end_speech = ph[-1]["b"]
    DUR = round(end_speech + TAIL, 3)

    def find(phrase, quand=None, last=False):
        """Instant (début ou fin) d'un mot/expression dans une phrase."""
        ws = [w for w in words if w["phrase"] == phrase]
        if not quand:
            return ws[-1]["b"] if last else ws[0]["a"]
        q = norm(quand)
        nw = [" ".join(norm(w["w"])) for w in ws]
        for i in range(len(ws)):
            seq = " ".join(nw[i:i + len(q) + 2]).split()
            if seq[:len(q)] == q:
                return ws[i]["a"]
        raise SystemExit(f"« {quand} » introuvable dans la phrase {phrase} : {ph[phrase]['texte']}")

    def bound(v, phrase_default):
        """'jusqua'/'fin' : index de phrase (fin de cette phrase) ou expression (début de ce mot, phrase courante)."""
        if v is None:
            return find(phrase_default, last=True) + 0.35
        if isinstance(v, int):
            return find(v, last=True) + 0.35
        return find(phrase_default, v) - 0.05

    # --- sous-titres : découpage optimal par phrase (programmation dynamique)
    caps = []
    for p in ph:
        ws = [w for w in words if w["phrase"] == p["i"]]
        tx = [disp(w["w"]) for w in ws]
        n = len(ws)
        best = [0.0] + [float("inf")] * n
        back = [0] * (n + 1)
        for j in range(1, n + 1):
            for i in range(j - 1, -1, -1):
                L = len(" ".join(tx[i:j]))
                if L > CAP_HARD and j - i > 1:
                    break
                cost = (L - CAP_MAX) ** 2 * 3 if L > CAP_MAX else (CAP_MAX - L) ** 2 * 0.15
                last = re.sub(r"\W", "", tx[j - 1].lower().split("'")[-1])
                if j < n and last in WEAK:
                    cost += 60                       # jamais un petit mot en fin de ligne
                if j < n and re.search(r"[,:;]$", tx[j - 1]):
                    cost -= 25                       # couper à la ponctuation
                if j - i == 1 and len(tx[i]) <= 6 and n > 1:
                    cost += 20                       # pas de mot court orphelin
                if best[i] + cost < best[j]:
                    best[j], back[j] = best[i] + cost, i
        cuts, j = [], n
        while j > 0:
            cuts.append((back[j], j)); j = back[j]
        for i, j in reversed(cuts):
            caps.append({"phrase": p["i"], "t": round(max(0.0, ws[i]["a"] - 0.05), 3),
                         "w": [{"t": tx[k], "c": ws[k]["c"]} for k in range(i, j)]})
    caps[0]["t"] = 0.0

    # --- cartes
    cards = []
    for c in ep.get("cartes", []):
        a = find(c["phrase"], c.get("quand")) - 0.08
        b = bound(c.get("jusqua", c.get("fin")), c["phrase"])
        cards.append(dict(c, a=round(a, 3), b=round(b, 3)))
    # carte d'abonnement
    sub_i = next((p["i"] for p in ph if "abonne toi" in " ".join(norm(p["texte"]))), None)
    if sub_i is None:
        raise SystemExit("phrase « Abonne-toi pour plus de tips. » absente du script")
    pa, pb = ph[sub_i]["a"], ph[sub_i]["b"]
    nxt = ph[sub_i + 1]["a"] if sub_i + 1 < len(ph) else DUR - LOOP_T
    sub = {"type": "abonnement", "a": round(pa - 0.1, 3), "b": round(min(pb + 0.3, nxt - 0.06), 3),
           "clic": round(pa + 0.62 * (pb - pa), 3), "picto": ep.get("hero", {}).get("picto", "oeil")}
    cards.append(sub)
    cards.sort(key=lambda c: c["a"])
    for k in range(len(cards) - 1):                       # une seule carte à la fois
        cards[k]["b"] = round(min(cards[k]["b"], cards[k + 1]["a"] - 0.12), 3)
        if cards[k]["b"] - cards[k]["a"] < 0.6:
            print(f"attention : carte {cards[k].get('type')} très courte ({cards[k]['b'] - cards[k]['a']:.2f}s)")

    # --- accessoires (objets de scène autour du héros)
    acc = []
    for x in ep.get("accessoires", []):
        a = find(x["phrase"], x.get("quand")) - 0.05
        b = bound(x.get("fin"), x["phrase"])
        bar = x.get("barre")
        bt = None
        if bar is True:
            bt = (a + b) / 2
        elif isinstance(bar, int):
            bt = find(bar)
        acc.append(dict(x, a=round(a, 3), b=round(b, 3), barre_t=bt and round(bt, 3)))

    # --- HUD
    hud = ep.get("hud")
    if hud:
        st = [dict(s, t=round(0.0 if (s["phrase"] == 0 and not s.get("quand")) else find(s["phrase"], s.get("quand")), 3))
              for s in hud["etats"]]
        st.append(dict(st[0], t=round(ph[-1]["a"], 3)))   # retour à l'état initial pendant la relance
        hud = {"label": hud["label"], "etats": st}

    # --- caméra : un plan par phrase, retour au plan 0 pendant la relance
    cam = []
    for p in ph:
        s = SHOTS[0] if p["i"] in (0, len(ph) - 1) else SHOTS[1 + (p["i"] - 1) % (len(SHOTS) - 1)]
        cam.append({"t": round(max(0.0, p["a"] - 0.2), 3), "x": s[0], "y": s[1], "s": s[2]})
    cam[0]["t"] = 0.0

    # --- bruitages (lus par mix.py)
    fx = []
    for c in cards:
        if c["type"] == "abonnement":
            fx += [{"t": c["a"] + 0.05, "k": "pop", "f": 800}, {"t": c["clic"], "k": "tick"}, {"t": c["clic"] + 0.08, "k": "pop", "f": 1400}]
        else:
            fx.append({"t": c["a"] + 0.05, "k": "pop", "f": {"etude": 800, "chiffre": 1200, "conseil": 1000}.get(c["type"], 900)})
            if c["type"] == "etude" and c.get("tampon"):
                fx.append({"t": c["a"] + 0.95, "k": "thump", "f": 70})
            if c["type"] == "chiffre" and c.get("compteur"):
                fx += [{"t": c["a"] + 0.3 + 0.2 * j, "k": "tick"} for j in range(5)]
            if c["type"] == "comparaison":
                fx.append({"t": c["a"] + 0.55, "k": "pop", "f": 1100})
    for x in acc:
        fx.append({"t": x["a"] + 0.05, "k": "blop"})
        if x.get("barre_t"):
            fx.append({"t": x["barre_t"], "k": "thump", "f": 90})
    for s in (hud or {}).get("etats", [])[1:-1]:
        if s.get("couleur") == "menthe":
            fx.append({"t": s["t"] + 0.6, "k": "chime"})
    fx.sort(key=lambda e: e["t"])
    for e in fx:
        e["t"] = round(e["t"], 3)

    tl = {"num": ep["num"], "theme": ep["theme"], "dur": DUR, "loop_t": LOOP_T, "fps": 30,
          "hero": ep.get("hero", {}), "caps": caps, "cards": cards, "acc": acc, "hud": hud, "cam": cam, "fx": fx,
          "phrases": ph}
    json.dump(tl, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"timeline : {DUR}s, {len(caps)} sous-titres, {len(cards)} cartes, {len(acc)} accessoires, {len(fx)} bruitages")


if __name__ == "__main__":
    main()
