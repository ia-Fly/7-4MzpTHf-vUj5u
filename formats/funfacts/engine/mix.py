#!/usr/bin/env python3
"""Mixage : voix + musique (boucle sans couture, ~-30 dBFS RMS, ducking 75 %) + bruitages synthétisés (timeline > fx),
loudness finale -14 LUFS.

  mix.py TIMELINE.json VOIX.wav MIX.wav [--music formats/funfacts/score.mp3] [--voice-only VOIX_SEULE.wav]
"""
import argparse, json

import librosa
import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

SR = 48000


def bp(x, lo, hi):
    return sosfiltfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline"); ap.add_argument("voice"); ap.add_argument("out")
    ap.add_argument("--music", default=None); ap.add_argument("--voice-only")
    ap.add_argument("--duck", type=float, default=0.75)
    ap.add_argument("--music-db", type=float, default=-30.0)
    a = ap.parse_args()
    T = json.load(open(a.timeline)); D = T["dur"]; N = int(round(D * SR))
    v = librosa.load(a.voice, sr=SR, mono=True)[0]
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.89
    voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
    # fondu de 20 ms en fin pour la boucle
    voice[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    voice = voice + 0.25 * bp(voice, 2000, 5000)                 # présence légère (la voix est déjà traitée)

    out = np.zeros(N)

    def put(t, x, g):
        i = int(t * SR)
        if i >= N: return
        e = min(N, i + len(x)); out[i:e] += g * x[:e - i]

    def pop(t, g=0.07, f0=900):
        n = int(0.09 * SR); tt = np.arange(n) / SR
        put(t, np.sin(2 * np.pi * (f0 + 800 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 45), g)

    def tick(t, g=0.06):
        n = int(0.03 * SR); x = np.random.RandomState(int(t * 100)).randn(n) * np.exp(-np.arange(n) / SR * 250)
        x = np.convolve(x, [1, -0.95], "same"); put(t, x / np.max(np.abs(x)), g)

    def thump(t, g=0.12, f=70):
        n = int(0.35 * SR); tt = np.arange(n) / SR
        x = np.sin(2 * np.pi * (f + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
        put(t, x + np.random.RandomState(7).randn(n) * np.exp(-tt * 60) * 0.3, g)

    def chime(t, g=0.05):
        for j, f in enumerate([1320, 1760, 2640]):
            n = int(0.6 * SR); tt = np.arange(n) / SR; put(t + j * 0.07, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7), g)

    def blop(t, g=0.08):
        n = int(0.12 * SR); tt = np.arange(n) / SR; put(t, np.sin(2 * np.pi * (300 + 500 * tt / 0.12) * tt) * np.exp(-tt * 25), g)

    def whoosh(t, g=0.06, d=0.38):
        n = int(d * SR); tt = np.arange(n) / SR
        x = np.random.RandomState(int(t * 1000) % 2**31).randn(n)
        lo = bp(x, 300, 1200); hi = bp(x, 1500, 5000); k = tt / d          # balayage grave -> aigu
        env = np.sin(np.pi * k) ** 2
        y = (lo * (1 - k) + hi * k) * env
        put(t, y / (np.max(np.abs(y)) + 1e-9), g)

    for e in T["fx"]:
        if e["k"] == "whoosh": whoosh(e["t"], e.get("g", 0.06)); continue
        k, t = e["k"], e["t"]
        if k == "pop": pop(t, 0.08 if e.get("f", 900) >= 1300 else 0.07, e.get("f", 900))
        elif k == "tick": tick(t, 0.09 if any(c.get("clic") == t for c in T["cards"]) else 0.05)
        elif k == "thump": thump(t, 0.12, e.get("f", 70))
        elif k == "chime": chime(t)
        elif k == "blop": blop(t)

    mix = voice + out
    if a.music:
        m = librosa.load(a.music, sr=SR, mono=True)[0]; X = int(1.5 * SR)
        while len(m) < N + X: m = np.concatenate([m, m])
        mus = m[:N].copy(); fi = np.linspace(0, 1, X)
        mus[:X] = m[:X] * fi + m[N:N + X] * (1 - fi)             # boucle sans couture
        mus = mus / (np.sqrt(np.mean(mus ** 2)) + 1e-9) * 10 ** (a.music_db / 20)
        env = np.abs(voice); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, "same"); env = np.clip(env / 0.08, 0, 1)
        mus_d = (mus - bp(mus, 350, 3500) * 0.6 * env) * (1 - a.duck * env)
        mix = mix + mus_d
    meter = pyln.Meter(SR)
    lu = meter.integrated_loudness(mix)
    mix = mix * 10 ** ((-13.4 - lu) / 20)
    mix = np.tanh(mix * 1.2) / 1.2
    mix = mix / max(1, np.max(np.abs(mix)) / 0.89)
    final = meter.integrated_loudness(mix)
    sf.write(a.out, mix.astype(np.float32), SR)
    if a.voice_only:
        sf.write(a.voice_only, (voice / (np.max(np.abs(voice)) + 1e-9) * 0.89).astype(np.float32), SR)
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    print(f"mix : {final:.1f} LUFS, voix {db(voice):.1f} dB, fx {db(out):.1f} dB" + (f", musique {db(mus_d):.1f} dB (avant ducking {db(mus):.1f})" if a.music else ""))


if __name__ == "__main__":
    main()
