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
SHOTS = [(540, 900, 1.00), (600, 820, 1.18), (480, 840, 1.14), (560, 870, 1.22), (520, 820, 1.16)]


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in s if not unicodedata.combining(c))).split()


_U = "zero un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split()
_D = {20: "vingt", 30: "trente", 40: "quarante", 50: "cinquante", 60: "soixante"}


def _lettres(n):
    """0..999 en lettres : liste de mots sans trait d'union ni pluriel."""
    if n >= 100:
        return ([] if n < 200 else _lettres(n // 100)) + ["cent"] + (_lettres(n % 100) if n % 100 else [])
    if n < 17: return [_U[n]]
    if n < 20: return ["dix", _U[n - 10]]
    if n < 70:
        d, u = n // 10 * 10, n % 10
        return [_D[d]] + (["et", "un"] if u == 1 else [_U[u]] if u else [])
    if n < 80: return ["soixante"] + (["et"] if n == 71 else []) + _lettres(n - 60)
    return ["quatre", "vingt"] + (_lettres(n - 80) if n > 80 else [])


NOMBRES = {" ".join(_lettres(n)): n for n in range(1000)}


def _atomes(w):
    t = " ".join(norm(w)).split()
    return [{"cents": "cent", "vingts": "vingt", "une": "un"}.get(x, x) for x in t]


def _valeur(at):
    """Mots -> entier, ou None si ce n'est pas un nombre bien formé."""
    if at.count("mille") == 1:
        k = at.index("mille"); g, d = " ".join(at[:k]), " ".join(at[k + 1:])
        if (g and NOMBRES.get(g, 0) < 2) or (d and not NOMBRES.get(d)): return None
        return (NOMBRES[g] if g else 1) * 1000 + (NOMBRES[d] if d else 0)
    return NOMBRES.get(" ".join(at))


def nombres(ws):
    """Regroupe les nombres écrits en plusieurs mots : « cent cinquante » -> 150, « un virgule huit » -> 1,8,
    « trente et un pour cent » -> 31 %. « un / une » seul reste en lettres. Les instants viennent du premier mot."""
    def lire(i):
        for j in range(min(len(ws), i + 9), i, -1):
            if any(re.search(r"[^\w]$", ws[k]["w"]) for k in range(i, j - 1)): continue      # ponctuation au milieu
            if not all(re.fullmatch(r"[A-Za-zÀ-ÿ-]+[^\w]*", ws[k]["w"]) for k in range(i, j)): continue
            v = _valeur([a for k in range(i, j) for a in _atomes(ws[k]["w"])])
            if v is not None: return v, j
        return None, i

    out, i = [], 0
    while i < len(ws):
        v, j = lire(i)
        if v is None:
            out.append(ws[i]); i += 1; continue
        t = f"{v:,}".replace(",", "\u00a0") if v >= 10000 else str(v)
        nu = lambda k: not re.search(r"[^\w]$", ws[k]["w"])
        seul = v == 1 and j == i + 1
        if j + 1 < len(ws) and nu(j - 1) and ws[j]["w"].lower() == "virgule":
            d, j2 = lire(j + 1)
            if d is not None: t, j, seul = f"{t},{d}", j2, False
        if j + 1 < len(ws) and nu(j - 1) and ws[j]["w"].lower() == "pour" and _atomes(ws[j + 1]["w"]) == ["cent"]:
            t, j, seul = t + "\u00a0%", j + 2, False
        # « neuf » adjectif (un pneu neuf) : un chiffre isolé en fin de groupe, sans nom derrière
        if seul or (v == 9 and j == i + 1 and re.search(r"[.,;:?!]", ws[i]["w"]) and not (i and norm(ws[i - 1]["w"])[-1:] in (["sur"], ["a"], ["de"]))):
            out.append(ws[i]); i += 1; continue
        fin = re.search(r"[^\w]*$", ws[j - 1]["w"]).group()
        out.append(dict(ws[i], w=t + fin, b=ws[j - 1].get("b"), c=next((ws[k]["c"] for k in range(i, j) if ws[k]["c"]), "")))
        i = j
    return out


def scene_de(ep):
    """Décor : champ `scene` du scénario, sinon déduit du picto principal."""
    if ep.get("scene"): return ep["scene"]
    return {"voiture": "route", "couple": "couple", "groupe": "groupe"}.get(ep.get("hero", {}).get("picto"), "personne")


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
        ws = nombres([w for w in words if w["phrase"] == p["i"]])
        tx = [w["w"] for w in ws]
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

    # --- accroche (3 premières secondes) : titre complet dès l'image 0, zoom arrière immédiat, choc sur le mot rouge
    fin0 = ph[0]["b"]
    reds = [w["a"] for w in words if w["phrase"] == 0 and w["c"]]
    choc = round(min(max(reds[0] if reds else fin0 * 0.6, 0.7), max(0.7, fin0 - 0.2)), 3)
    if not ep.get("eclate"):
        cam = [{"t": 0.0, "x": 560, "y": 850, "s": 1.25}, {"t": 0.04, "x": 540, "y": 900, "s": 1.0}] + \
              ([{"t": round(max(0.95, choc - 0.1), 3), "x": 580, "y": 880, "s": 1.2}] if choc + 0.5 < ph[1]["a"] else []) + cam[1:]
    acr = None
    if ep.get("accroche"):
        acr, c = [], ""
        for line in ep["accroche"].upper().split("|"):
            L = []
            for tok in line.split():
                if tok.startswith("*"): c = "r"
                if tok.startswith("_"): c = "g"
                L.append({"t": tok.strip("*_") if not re.search(r"[*_][.,!?…]+$", tok) else re.sub(r"[*_]", "", tok), "c": c})
                if re.search(r"[*_][.,!?…]*$", tok): c = ""
            acr.append(L)
    acr_b = round(min([ph[1]["a"]] + [k["a"] for k in cards]), 3)

    if acr:                                                  # les accessoires attendent que le titre soit parti
        for x in acc: x["a"] = max(x["a"], acr_b)
        acc = [x for x in acc if x["b"] - x["a"] > 0.5]

    # --- vue éclatée : l'objet (engine/eclates/<objet>.json) remplace le héros ; fenêtres où il s'éclate
    ecl = None
    if ep.get("eclate"):
        E = ep["eclate"]
        obj = json.load(open(f"{__import__('os').path.dirname(__file__)}/eclates/{E['objet']}.json"))
        sc, wins = obj.get("echelle", 1.0), []
        for w in E["fenetres"]:
            a = find(w["phrase"], w.get("quand")) - 0.1
            b = find(w.get("fin", w["phrase"]), last=True) + 0.2
            win_ = {"a": round(a, 3), "b": round(b, 3)}
            fo = w.get("focus")
            if fo:
                pc = next(p for p in obj["pieces"] if p["id"] == fo["piece"])
                pt = pc.get("points", {}).get(fo.get("point"), pc["ancre"])
                ft = find(fo["phrase"], fo.get("quand")) - 0.1
                fx_, fy_ = 540 + (pt[0] + pc["d"][0]) * sc, 880 + (pt[1] + pc["d"][1]) * sc
                win_["focus"] = {"piece": fo["piece"], "t": round(ft, 3), "x": round(fx_, 1), "y": round(fy_, 1)}
            wins.append(win_)
        # caméra : plan large pendant l'éclaté, zoom sur le point clé au focus, retour large avant ré-assemblage
        for w in wins:
            for c in cam:                                     # un plan qui démarre en fin de ré-assemblage attend sa fin
                if w["b"] - 0.45 <= c["t"] < w["b"]: c["t"] = w["b"]
            cam = [c for c in cam if not (w["a"] <= c["t"] < w["b"])]
            cam.append({"t": w["a"], "x": 540, "y": 880, "s": 1.0})
            if "focus" in w:
                f = w["focus"]
                z = E.get("zoom", 1.6)                        # décalé à droite pour garder la légende dans le cadre
                cam.append({"t": f["t"], "x": round(f["x"] + 150 / z, 1), "y": f["y"], "s": z})
                cam.append({"t": round(w["b"] - 1.0, 3), "x": 540, "y": 880, "s": 1.0})
        cam.sort(key=lambda c: c["t"])
        ecl = {"obj": obj, "win": wins}

    # --- transitions entre plans (balayage / flash, alternés), sauf au moment où l'objet s'éclate
    trans = []
    for p in ph[1:]:
        t0 = round(p["a"] - 0.12, 3)
        if ecl and any(abs(t0 - w["a"]) < 0.5 or w["a"] < t0 < w["b"] - 0.45 for w in ecl["win"]):
            continue
        if ecl:                                               # pas de balayage pendant le ré-assemblage
            t0 = max([t0] + [w["b"] for w in ecl["win"] if w["b"] - 0.45 <= t0 < w["b"]])
        trans.append({"t": t0, "k": "wipe" if len(trans) % 2 == 0 else "flash"})

    # --- bruitages (lus par mix.py)
    fx = [{"t": 0.0, "k": "thump", "f": 60}, {"t": 0.0, "k": "whoosh", "g": 0.09},      # la 1re demi-seconde frappe
          {"t": choc, "k": "thump", "f": 75}, {"t": round(choc + 0.02, 3), "k": "pop", "f": 700}]
    for tr in trans:
        fx.append({"t": tr["t"] - 0.06, "k": "whoosh", "g": 0.05})
    if ecl:
        n = len(ecl["obj"]["pieces"])
        for w in ecl["win"]:
            fx.append({"t": w["a"], "k": "whoosh", "g": 0.09})
            fx += [{"t": w["a"] + 0.15 + 0.12 * j, "k": "blop"} for j in range(n)]
            if "focus" in w:
                fx.append({"t": w["focus"]["t"] + 0.1, "k": "thump", "f": 80})
            fx.append({"t": w["b"] - 0.05, "k": "thump", "f": 140})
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
          "hero": ep.get("hero", {}), "caps": caps, "cards": cards, "acc": acc, "hud": hud, "cam": cam, "fx": fx, "trans": trans, "eclate": ecl,
          "phrases": ph, "choc": choc, "fin0": fin0, "accroche": acr, "acr_b": acr_b, "scene": scene_de(ep),
          "montage": ep.get("montage", "nuit"), "variante": ep["num"] if ep.get("montage") else 0}
    json.dump(tl, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"timeline : {DUR}s, {len(caps)} sous-titres, {len(cards)} cartes, {len(acc)} accessoires, {len(fx)} bruitages")


if __name__ == "__main__":
    main()
