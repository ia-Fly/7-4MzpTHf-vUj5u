"""Moteur ElevenLabs (API officielle) pour tts_local.py. Bibliothèque standard seulement.

Clé : ~/.config/elevenlabs.env  ->  ELEVENLABS_API_KEY=...   (chmod 600, jamais dans le dépôt)
Toute impossibilité (pas de clé, crédits épuisés, réseau...) lève Indispo : l'appelant passe au moteur local.
"""
import json, re, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

CLE = Path.home() / ".config/elevenlabs.env"
API = "https://api.elevenlabs.io/v1/text-to-speech/{}?output_format=mp3_44100_128"
LEDGER = Path(__file__).resolve().parents[1] / "elevenlabs/ledger.jsonl"


class Indispo(Exception):
    pass


def cle():
    if CLE.exists():
        for l in CLE.read_text().splitlines():
            if l.strip().startswith("ELEVENLABS_API_KEY="):
                k = l.split("=", 1)[1].strip().strip("\"'")
                if k: return k
    raise Indispo(f"pas de clé API dans {CLE}")


def jouer(phrases):
    """Ajoute les indications de jeu (balises eleven_v4, jouées et non lues). Une balise tient jusqu'à la suivante."""
    out, prec = [], None
    for i, p in enumerate(phrases):
        b = p.lower()
        if i == 0: t = "excited"
        elif re.search(r"abonne|prends|respire", b): t = "warmly"
        elif re.search(r"jamais|danger|mort|grave|attention|urgence|accident|erreur", b): t = "serious"
        elif b.endswith("?"): t = "curious"
        elif b.endswith("!"): t = "excited"
        elif i == len(phrases) - 1: t = "mischievously"
        else: t = "lively"
        out.append(p if t == prec else f"[{t}] {p}"); prec = t
    return " ".join(out)


def genere(texte, voice_id, dest, modele="eleven_v4", episode="?"):
    k = cle()
    corps = json.dumps({"text": texte, "model_id": modele, "language_code": "fr"}).encode()
    for essai in range(3):
        req = urllib.request.Request(API.format(voice_id), data=corps, method="POST",
                                     headers={"xi-api-key": k, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                son, cout = r.read(), r.headers.get("character-cost")
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:300]
            if "quota_exceeded" in msg: raise Indispo("crédits ElevenLabs épuisés")
            if e.code == 429 or e.code >= 500:
                if essai < 2: time.sleep(10 * (essai + 1)); continue
            raise Indispo(f"HTTP {e.code} : {msg}")
        except OSError as e:                      # pas de nouvel essai : la requête a pu être facturée
            raise Indispo(f"réseau : {e}")
    if len(son) < 5000: raise Indispo("réponse audio vide")
    dest = Path(dest); dest.parent.mkdir(parents=True, exist_ok=True); dest.write_bytes(son)
    with open(LEDGER, "a") as f:
        f.write(json.dumps({"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "episode": episode, "name": dest.name,
                            "what": f"voix {voice_id} {modele} (API)", "credits": float(cout or len(texte))}, ensure_ascii=False) + "\n")
    return dest
