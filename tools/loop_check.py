#!/usr/bin/env python3
"""Vérifie que la vidéo boucle : dernière image identique à la première (écart moyen < 1,5/255).
    python3 tools/loop_check.py VIDEO.mp4"""
import subprocess, sys

import numpy as np


def frame(v, last):
    args = ["ffmpeg", "-v", "error"] + (["-sseof", "-0.05"] if last else []) + ["-i", v]
    args += (["-update", "1"] if last else ["-frames:v", "1"]) + ["-f", "rawvideo", "-pix_fmt", "gray", "-s", "270x480", "-"]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8)[-270 * 480:].astype(float)


v = sys.argv[1]
d = float(np.mean(np.abs(frame(v, False) - frame(v, True))))
print(f"boucle : écart moyen première/dernière image = {d:.2f}/255 ->", "OK" if d < 1.5 else "À CORRIGER")
sys.exit(0 if d < 1.5 else 1)
