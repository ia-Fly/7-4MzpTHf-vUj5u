#!/usr/bin/env python3
"""Valide les scénarios de la file fun facts (formats/funfacts/file/*.json). Aucune IA : contrôles déterministes.

  python3 tools/queue_check.py                 tous les scénarios de la file
  python3 tools/queue_check.py F.json [...]    ces fichiers
  options : --offline (ne télécharge pas les sources)  --count (affiche seulement la taille de la file)

Contrôles : champs obligatoires, catégorie connue, longueur (50–100 mots ; viser 55–75), accroche et potentiel, phrase d'abonnement, relance finale
« souviens-toi : » (« demande-toi : » si l'accroche est une question), pictos et objets éclatés existants, repères (phrase / quand) présents dans le script, doublons
(id, titre, titres ou scripts trop proches, même source + même preuve) avec tout ce qui a déjà existé, et SOURCE : la page répond et contient chaque mot-preuve (`preuves`).
Code retour 0 si tout est bon, 1 sinon. Les pages téléchargées sont gardées en cache (~/studio-local/cache/sources).
"""
import hashlib, html, json, re, subprocess, sys, unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FF = REPO / "formats/funfacts"
FILE = FF / "file"
PUB = FILE / "publies"
REJ = FILE / "rejetes"
PICTOS = {p.stem for p in (FF / "engine/pictos").glob("*.svg")}
OBJETS = {p.stem: json.load(open(p)) for p in (FF / "engine/eclates").glob("*.json")}
CACHE = Path.home() / "studio-local/cache/sources"
CATS = {"voiture", "quotidien", "famille", "metiers", "objet", "probleme", "psycho"}
CARTES = {"etude", "chiffre", "comparaison", "jauge", "bulle", "conseil"}
COULEURS = {"rouge", "menthe", "blanc", None}
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

sys.path.insert(0, str(FF / "engine"))
from script_utils import phrases_of  # noqa: E402


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9%]+", " ", s).split())


def page_text(url):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".txt")
    if f.exists():
        return f.read_text()
    r = subprocess.run(["curl", "-sSL", "--max-time", "30", "-A", UA, "-H", "Accept-Language: fr,en;q=0.8",
                        "-w", "\n%{http_code}", url], capture_output=True)
    body, _, code = r.stdout.decode("utf-8", "replace").rpartition("\n")
    if r.returncode or not code.startswith("2"):
        raise RuntimeError(f"source injoignable (HTTP {code or '?'}, curl {r.returncode})")
    if body.startswith("%PDF") or url.lower().endswith(".pdf"):
        tmp = CACHE / "tmp.pdf"; tmp.write_bytes(r.stdout.rpartition(b"\n")[0])
        body = subprocess.run(["pdftotext", "-q", str(tmp), "-"], capture_output=True, text=True).stdout
    body = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", body)
    txt = norm(html.unescape(re.sub(r"<[^>]+>", " ", body)))
    f.write_text(txt)
    return txt


STOP = set("le la les l de du des d un une ta tes ton ma mes mon sa ses son ce cet cette ces et ou a au aux pour par que qui qu "
           "ne n pas tu te t je j il elle on en y se s sur dans avec sans plus tres est c leur leurs nos vos notre votre "
           "jamais toujours fois tout tous toute chez comme mais si ca cela c est sont etre avoir fait faire peut".split())


def words(s):
    return {w for w in norm(re.sub(r"[*_]", "", s)).split() if len(w) > 2 and w not in STOP}


def jac(a, b):
    return len(a & b) / max(1, len(a | b))


def same_subject(a, b):
    """Raison si a et b traitent le même sujet, sinon None (déterministe, volontairement strict)."""
    if not b.get("titre"): return None
    if a.get("id") and norm(a["id"]) == norm(b.get("id", "")): return "même id"
    if norm(a["titre"]) == norm(b["titre"]): return "même titre"
    ta, tb = words(a["titre"]), words(b["titre"])
    if len(ta & tb) >= 2 and jac(ta, tb) >= 0.5: return f"titres trop proches ({jac(ta, tb):.0%})"
    sa, sb = words(a.get("script", "")), words(b.get("script", ""))
    if jac(sa, sb) >= 0.30: return f"scripts trop proches ({jac(sa, sb):.0%})"
    if a.get("source_url") == b.get("source_url") and {norm(x) for x in a.get("preuves", [])} & {norm(x) for x in b.get("preuves", [])}:
        return "même source et même preuve"
    return None


def check(path, ep, seen, offline=False):
    E = []
    for k in ("id", "categorie", "theme", "titre", "script", "source_nom", "source_url", "legende", "hero", "preuves", "accroche", "potentiel"):
        if not ep.get(k):
            E.append(f"champ manquant : {k}")
    if E:
        return E
    if ep["categorie"] not in CATS:
        E.append(f"catégorie inconnue : {ep['categorie']} (attendu {sorted(CATS)})")
    if not re.fullmatch(r"[a-z0-9-]{3,60}", ep["id"]) or Path(path).stem != ep["id"]:
        E.append("id invalide ou différent du nom de fichier")
    ph = phrases_of(ep["script"])
    nw = len(re.sub(r"[*_]", "", ep["script"]).split())
    if not 50 <= nw <= 100:
        E.append(f"longueur {nw} mots (attendu 50–100)")
    acr = [re.sub(r"[*_]", "", l).strip() for l in str(ep["accroche"]).split("|")]
    if not 1 <= len(acr) <= 2 or any(not 3 <= len(l) <= 22 for l in acr):
        E.append("accroche : 1 ou 2 lignes séparées par « | », 22 caractères maximum par ligne")
    if not re.search(r"\*[^*]+\*|_[^_]+_", str(ep["accroche"])):
        E.append("accroche : un mot fort entre *…* (rouge) ou _…_ (menthe)")
    if ep["potentiel"] not in (1, 2, 3, 4, 5):
        E.append("potentiel : note entière de 1 à 5")
    if ep.get("voix") not in (None, "homme", "femme"):
        E.append(f"voix inconnue : {ep.get('voix')}")
    if ep.get("scene") not in (None, "personne", "couple", "groupe", "route"):
        E.append(f"scène inconnue : {ep.get('scene')}")
    p0 = len(re.sub(r"[*_]", "", ph[0]).split()) if ph else 99
    if p0 > 20:
        E.append(f"1re phrase trop longue ({p0} mots, 20 maximum ; viser 12)")
    if ep["script"].count("*") % 2 or ep["script"].count("_") % 2:
        E.append("balisage * ou _ non fermé")
    if not any("abonne-toi pour plus de tips" in p.lower() for p in ph):
        E.append("phrase « Abonne-toi pour plus de tips. » absente")
    fin = "demande toi" if ph and ph[0].endswith("?") else "souviens toi"     # une accroche en question reboucle sur « demande-toi : »
    if not ph or not norm(ph[-1]).endswith(fin):
        E.append(f"la dernière phrase doit finir par « {fin.replace(' ', '-')} : » (relance de la boucle)")
    if ep.get("gabarit") not in (None, "chez-toi", "un-bon", "rappel"):
        E.append(f"gabarit inconnu : {ep.get('gabarit')}")
    if len(ep["legende"]) > 2200 or "#" not in ep["legende"]:
        E.append("légende trop longue ou sans hashtag")
    if "IA" not in ep["legende"]:
        E.append("légende : mention IA obligatoire (« 🤖 Vidéo réalisée avec l'IA »)")
    if len(ep["preuves"]) < 2:
        E.append("au moins 2 mots-preuves")

    def phrase_ok(where, i, quand=None):
        if not isinstance(i, int) or not 0 <= i < len(ph):
            E.append(f"{where} : phrase {i} hors script ({len(ph)} phrases)"); return
        if quand and norm(quand) not in norm(ph[i]):
            E.append(f"{where} : « {quand} » absent de la phrase {i} ({ph[i]})")

    def picto(where, n):
        if n and n not in PICTOS:
            E.append(f"{where} : picto inconnu « {n} »")

    picto("hero", ep["hero"].get("picto"))
    for k, c in enumerate(ep.get("cartes", [])):
        w = f"carte {k}"
        if c.get("type") not in CARTES: E.append(f"{w} : type inconnu {c.get('type')}")
        if c.get("couleur") not in COULEURS: E.append(f"{w} : couleur inconnue {c.get('couleur')}")
        phrase_ok(w, c.get("phrase"), c.get("quand"))
        picto(w, c.get("picto"))
        for s in ("gauche", "droite"):
            if s in c: picto(f"{w} {s}", c[s].get("picto"))
        if c.get("type") == "comparaison" and not ("gauche" in c and "droite" in c):
            E.append(f"{w} : comparaison sans gauche/droite")
        if c.get("type") in ("chiffre", "jauge") and not c.get("valeur"):
            E.append(f"{w} : valeur manquante")
    for k, a in enumerate(ep.get("accessoires", [])):
        phrase_ok(f"accessoire {k}", a.get("phrase"), a.get("quand")); picto(f"accessoire {k}", a.get("picto"))
    for k, s in enumerate((ep.get("hud") or {}).get("etats", [])):
        phrase_ok(f"hud {k}", s.get("phrase"), s.get("quand"))
    if ep.get("eclate"):
        o = OBJETS.get(ep["eclate"].get("objet"))
        if not o:
            E.append(f"objet éclaté inconnu : {ep['eclate'].get('objet')} (dispo : {sorted(OBJETS)})")
        else:
            ids = {p["id"] for p in o["pieces"]}
            for k, w in enumerate(ep["eclate"].get("fenetres", [])):
                phrase_ok(f"éclaté {k}", w.get("phrase"), w.get("quand"))
                if "fin" in w: phrase_ok(f"éclaté {k} fin", w["fin"])
                f = w.get("focus")
                if f:
                    phrase_ok(f"éclaté {k} focus", f.get("phrase"), f.get("quand"))
                    if f.get("piece") not in ids: E.append(f"éclaté {k} : pièce inconnue {f.get('piece')}")
    # doublons : jamais deux fois le même sujet (comparé à TOUT ce qui a existé : file, prêts, publiés, rejetés)
    for q, o in seen:
        if Path(q).resolve() == Path(path).resolve() or (o.get("id") == ep["id"] and q.endswith("episode.json")
                                                        and FILE not in Path(path).resolve().parents):
            continue
        why = same_subject(ep, o)
        if why:
            E.append(f"doublon de {Path(q).parent.name + '/' if q.endswith('episode.json') else ''}{Path(q).name} ({why})")
            break
    # source
    if not offline:
        try:
            txt = page_text(ep["source_url"])
            miss = [p for p in ep["preuves"] if norm(p) not in txt]
            if miss:
                E.append(f"source : mots-preuves introuvables dans la page : {miss}")
        except RuntimeError as e:
            E.append(f"source : {e}")
    return E


def queue():
    return sorted(p.resolve() for p in FILE.glob("*.json"))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--count" in sys.argv:
        print(len(queue())); return
    files = [Path(a).resolve() for a in args] or queue()
    seen = []                                     # tout ce qui a existé : file, prêts (ep*/), publiés, rejetés
    for p in [*queue(), *PUB.glob("*.json"), *REJ.glob("*.json"), *FF.glob("ep*/episode.json")]:
        try: seen.append((str(p.resolve()), json.load(open(p))))
        except Exception: continue
    bad = 0
    for p in files:
        try:
            ep = json.load(open(p))
        except Exception as e:
            print(f"✗ {p.name} : JSON invalide ({e})"); bad += 1; continue
        errs = check(p, ep, seen, "--offline" in sys.argv)
        if errs:
            bad += 1; print(f"✗ {p.name}"); [print("    -", e) for e in errs]
        else:
            print(f"✓ {p.name}")
    print(f"{len(files) - bad}/{len(files)} valides")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
