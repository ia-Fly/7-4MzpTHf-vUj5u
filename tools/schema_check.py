#!/usr/bin/env python3
"""Contrôle automatique d'un schéma (aucune IA) : python3 tools/schema_check.py DOSSIER [--offline]
Fiche et légende, doublons, source (la page contient les preuves), code sans accès extérieur, erreurs JS, calculs refaits en Python,
boucle, mouvement dès le début, textes (débordement, chevauchement, taille). Écrit DOSSIER/build/planche.png et grand_*.png. Code 0 si tout est bon."""
import os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; PY = Path.home() / "studio-local/venvs/studio/bin/python"
if Path(sys.prefix).resolve() != PY.parent.parent.resolve(): os.execv(PY, [str(PY), *sys.argv])
import ast, asyncio, glob, io, json, math, operator, re
import numpy as np
from PIL import Image
sys.path[:0] = [str(REPO / "tools"), str(REPO / "formats/schema/engine")]
import queue_check as qc  # noqa: E402
from son import TYPES  # noqa: E402
import moteur  # noqa: E402
THEMES = {"schema": ["ville", "cuisine", "corps", "transport", "nature", "maison", "loisirs", "objet"], "pixel": ["maison", "bureau", "cuisine", "voiture", "loisirs", "outils"]}
INTERDIT = r"\b(fetch|XMLHttpRequest|WebSocket|EventSource|Worker|import|require|eval|Function|constructor|document|window|globalThis|self|top|parent|location|navigator|localStorage|indexedDB|setTimeout|setInterval|requestAnimationFrame|Date|performance|Image)\b|Math\.random|__\w+|\\u|\\x"
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}
FCT = {"abs": abs, "min": min, "max": max, "sqrt": math.sqrt, "exp": math.exp, "log": math.log, "sin": math.sin, "cos": math.cos, "tan": math.tan}


def calc(e):
    if isinstance(e, str): e = ast.parse(e, mode="eval").body
    if isinstance(e, ast.Constant) and isinstance(e.value, (int, float)): return e.value
    if isinstance(e, ast.Name) and e.id == "pi": return math.pi
    if isinstance(e, ast.BinOp): return OPS[type(e.op)](calc(e.left), calc(e.right))
    if isinstance(e, ast.UnaryOp): return OPS[type(e.op)](calc(e.operand))
    if isinstance(e, ast.Call) and isinstance(e.func, ast.Name): return FCT[e.func.id](*map(calc, e.args))
    raise ValueError("calcul non autorisé (nombres, + - * / **, fonctions simples)")


def fiche(d, E, P, offline):
    for k in ("id", "theme", "titre", "reponse", "hypotheses", "source_nom", "source_url", "preuves", "verifs", "legende"):
        if not E.get(k): P.append(f"champ manquant : {k}")
    if P: return
    if not re.fullmatch(r"[a-z0-9-]{3,60}", E["id"]): P.append("id : minuscules, chiffres et tirets")
    T_ = THEMES[moteur.engine(d).parent.name]
    if E["theme"] not in T_: P.append(f"theme inconnu, choisir parmi {T_}")
    if len(E["titre"]) > 95: P.append("titre > 95 caractères")
    L = E["legende"]
    if not 120 <= len(L) <= 1500: P.append("légende : 120 à 1500 caractères")
    if "IA" not in L or "#lesaviezvous" not in L: P.append("légende : mention « 🤖 Vidéo réalisée avec l'IA » et #lesaviezvous obligatoires")
    for f in [x for s in ("schema", "pixel") for m in ("[sp][0-9]*/episode.json", "refuses/*.json") for x in glob.glob(str(REPO / "formats" / s / m))]:
        if Path(f).parent.resolve() == d: continue
        o = json.load(open(f))
        if o["id"] == E["id"] or qc.jac(qc.words(o["titre"]), qc.words(E["titre"])) > .5: P.append(f"doublon de « {o['titre']} »")
    if not str(E["source_url"]).startswith("https://"): P.append("source_url : https obligatoire")
    elif not offline:
        try:
            T = qc.page_text(E["source_url"])
            for x in E["preuves"]:
                if len(qc.norm(x)) < 12: P.append(f"preuve trop courte : {x}")
                elif qc.norm(x) not in T: P.append(f"preuve absente de la page source : « {x} »")
        except Exception as e: P.append(str(e))


async def scene(d, E, P):
    js = (d / "sujet.js").read_text()
    if m := re.search(INTERDIT, re.sub(r"//.*", "", js)): P.append(f"sujet.js : « {m[0]} » interdit"); return
    if len(js) > 40000: P.append("sujet.js > 40 000 caractères"); return
    err = []; b_ = d / "build"; b_.mkdir(exist_ok=True)
    async with moteur.navigateur() as b:
        p = await moteur.page(b, d, err)
        if err: P.extend("JS : " + e for e in err); return
        async def img(t): await p.evaluate(f"render({t})"); return Image.open(io.BytesIO(await p.screenshot(type="png"))).convert("RGB")
        g = lambda i: np.asarray(i.convert("L").resize((270, 480)), float)
        T, sons, courbes, fin = await p.evaluate("[SUJET.duree, SUJET.sons||[], (SUJET.courbes||[]).map(g=>[g.min||0,g.max,...g.reperes]), SUJET.titre.length]")
        if not 10 <= T <= 16: P.append("duree : 10 à 16 s")
        if fin > 2: P.append("titre : 2 lignes au plus")
        for s in sons:
            if s.get("type") not in TYPES or not 0 <= s.get("t", -1) <= T: P.append(f"son invalide : {s}")
        if len(sons) < 2: P.append("au moins 2 bruitages dans sons")
        a, z = g(await img(0)), g(await img(T - 1 / 60)); e = np.abs(a - z).mean()
        if e > .8: P.append(f"boucle : saut de {e:.2f}/255 entre la dernière et la première image (max 0,8)")
        fl = [g(await img(x)) for x in (0, .5, 1, 1.5, 2)]; mv = max((np.abs(x - fl[0]) > 12).mean() for x in fl[1:]) * 100
        if mv < 1: P.append(f"départ trop figé : {mv:.1f} % de l'image bouge en 2 s (min 1 %)")
        for k, (mi, ma) in enumerate([(c[0], c[1]) for c in courbes]):
            V = await p.evaluate(f"Array.from({{length:400}},(_,i)=>SUJET.courbes[{k}].f(SUJET.etat({T}*i/400)))")
            if any(v is None or not math.isfinite(v) for v in V): P.append(f"courbe {k + 1} : valeur non numérique"); continue
            if min(V) < mi - 1e-6 or max(V) > ma * 1.03: P.append(f"courbe {k + 1} : valeurs {min(V):.3g} à {max(V):.3g}, hors de l'axe {mi}–{ma}")
            if max(V) - min(V) < .15 * (ma - mi): P.append(f"courbe {k + 1} : presque plate")
        if len(E["verifs"]) < 3: P.append("verifs : 3 calculs au moins")
        for v in E["verifs"]:
            try:
                x = await p.evaluate("([t,m])=>SUJET.etat(t)[m]", [v["t"], v["mesure"]]); y = calc(v["calcul"])
                if not isinstance(x, (int, float)) or abs(x - y) > max(.02 * abs(y), 1e-3): P.append(f"calcul faux à t={v['t']} : {v['mesure']} = {x} dans la scène, {y:.4g} attendu")
            except Exception as ex: P.append(f"verif illisible {v} : {ex}")
        vus = set(); N = 48
        for i in range(N):
            await p.evaluate(f"render({T * i / N})"); B = await p.evaluate("window.__textes"); t = f"t={T * i / N:.2f}"
            for j, q in enumerate(B):
                if (q["x0"] < 24 or q["x1"] > 1056 or q["y0"] < 90 or q["y1"] > 1740) and ("d", q["s"][:12]) not in vus:
                    vus.add(("d", q["s"][:12])); P.append(f"{t} : texte hors cadre « {q['s']} » (x {q['x0']:.0f}–{q['x1']:.0f}, y {q['y0']:.0f}–{q['y1']:.0f})")
                if q["sz"] < 22 and ("p", q["s"][:12]) not in vus: vus.add(("p", q["s"][:12])); P.append(f"{t} : texte trop petit « {q['s']} » ({q['sz']:.0f} px, min 22)")
                for r in B[j + 1:]:
                    if min(q["x1"], r["x1"]) - max(q["x0"], r["x0"]) > 3 and min(q["y1"], r["y1"]) - max(q["y0"], r["y0"]) > 3:
                        k = ("c", q["s"][:8], r["s"][:8])
                        if k not in vus: vus.add(k); P.append(f"{t} : textes superposés « {q['s']} » et « {r['s']} »")
        W = Image.new("RGB", (6 * 400, 2 * 711), "white")
        for i in range(12): W.paste((await img(T * i / 12)).resize((400, 711)), (i % 6 * 400, i // 6 * 711))
        W.save(b_ / "planche.png")
        for k, f in enumerate((.2, .55, .85)): (await img(T * f)).save(b_ / f"grand_{k}.png")
        if err: P.extend("JS : " + e for e in err[:3])


def controle(d, offline=False):
    d = Path(d).resolve(); P = []
    try: E = json.load(open(d / "episode.json"))
    except Exception as e: return [f"episode.json illisible : {e}"]
    fiche(d, E, P, offline)
    if not (d / "sujet.js").is_file(): return P + ["sujet.js absent"]
    if E.get("verifs"): 
        try: asyncio.run(scene(d, E, P))
        except Exception as e: P.append(f"scène : {str(e)[:500]}")
    return P


if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(A) != 1: sys.exit(__doc__)
    P = controle(A[0], "--offline" in sys.argv)
    print("\n".join("✗ " + x for x in P[:25]) if P else f"✓ tout est bon. Regarde maintenant {A[0]}/build/planche.png et grand_0/1/2.png"); sys.exit(bool(P))
