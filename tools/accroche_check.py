#!/usr/bin/env python3
"""Contrôle de rétention d'une vidéo fun facts (19/12/2026) : refuse une ouverture figée et les blancs dans la voix.

  python3 tools/accroche_check.py VIDEO.mp4 VOIX_SEULE.wav

- image : part de la zone de dessin (hors sous-titres) qui change pendant les 3 premières secondes, minimum 8 %
  (ép. 02 à 05, les plus vus : 8 à 42 % ; ép. 09 à 13, sous 160 vues : 1 à 5 %) ;
- voix : aucun blanc de plus de 1,0 s (l'ép. 14 avait deux trous de 2,7 s).
Code retour 0 si bon, 1 sinon.
"""
import subprocess, sys

import librosa
import numpy as np

MIN_CHANGE, MAX_BLANC = 8.0, 1.0


def change(video):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-t", "3", "-i", video, "-vf", "fps=10,scale=180:320", "-pix_fmt", "gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 320, 180).astype(float)[:, 65:215]
    return float((np.abs(a - a[0]).max(axis=0) > 25).mean() * 100)


def blanc(wav):
    y, sr = librosa.load(wav, sr=16000)
    iv = librosa.effects.split(y, top_db=32, frame_length=1024, hop_length=160)
    return max([(b[0] - a[1]) / sr for a, b in zip(iv, iv[1:])], default=0.0)


c, b = change(sys.argv[1]), blanc(sys.argv[2])
bad = [m for k, m in ((c < MIN_CHANGE, "ouverture trop figée"), (b > MAX_BLANC, "blanc trop long dans la voix")) if k]
print(f"accroche : {c:.0f} % de l'image change en 3 s (min {MIN_CHANGE:.0f}), plus long blanc {b:.2f} s (max {MAX_BLANC}) ->",
      "OK" if not bad else "À CORRIGER : " + ", ".join(bad))
sys.exit(1 if bad else 0)
