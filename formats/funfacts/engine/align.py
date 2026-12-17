#!/usr/bin/env python3
"""Cale chaque mot du script sur la voix (faster-whisper, horodatage par mot).

  align.py EPISODE.json VOIX.wav TIMING.json [--model small]

Les mots du script (pas ceux de Whisper) font foi : on aligne les deux suites, les mots non reconnus
sont interpolés entre leurs voisins. Repli si Whisper échoue : pauses librosa (top_db 32, trous < 0,18 s fusionnés),
réparties phrase par phrase au prorata des caractères.
"""
import argparse, difflib, json, re, unicodedata

import librosa
import numpy as np

from script_utils import tokens, phrases_of


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    w = "".join(c for c in w if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", w)


NUMS = {"0": "zero", "1": "un", "2": "deux", "3": "trois", "4": "quatre", "5": "cinq", "6": "six", "7": "sept",
        "8": "huit", "9": "neuf", "10": "dix", "20": "vingt", "100": "cent"}


def whisper_words(wav, model):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(wav, language="fr", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    out = []
    for s in segs:
        for w in s.words:
            for part in re.split(r"[\s'’-]+", w.word.strip()):
                n = norm(part)
                n = NUMS.get(n, n)
                if n:
                    out.append((n, w.start, w.end))
    return out


def fallback(toks, wav):
    y, sr = librosa.load(wav, sr=16000)
    iv = librosa.effects.split(y, top_db=32)
    merged = []
    for a, b in iv:
        if merged and (a - merged[-1][1]) / sr < 0.18:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    a0, b1 = merged[0][0] / sr, merged[-1][1] / sr
    total = sum(len(t["w"]) + 1 for t in toks)
    acc = 0
    for t in toks:
        t["a"] = a0 + (b1 - a0) * acc / total
        acc += len(t["w"]) + 1
        t["b"] = a0 + (b1 - a0) * acc / total
    return toks


def main():
    p = argparse.ArgumentParser()
    p.add_argument("episode"); p.add_argument("wav"); p.add_argument("out")
    p.add_argument("--model", default="small")
    a = p.parse_args()
    ep = json.load(open(a.episode))
    toks = tokens(ep["script"])
    dur = librosa.get_duration(path=a.wav)
    method = "whisper"
    try:
        ww = whisper_words(a.wav, a.model)
        # chaque token script peut contenir une apostrophe/trait d'union -> sous-mots
        sub = []
        for i, t in enumerate(toks):
            for part in re.split(r"['’-]+", t["w"]):
                n = norm(part)
                if n:
                    sub.append((n, i))
        sm = difflib.SequenceMatcher(a=[s[0] for s in sub], b=[w[0] for w in ww], autojunk=False)
        times = {}
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                ti = sub[blk.a + k][1]
                _, s0, s1 = ww[blk.b + k]
                lo, hi = times.get(ti, (s0, s1))
                times[ti] = (min(lo, s0), max(hi, s1))
        matched = len(times) / max(1, len(toks))
        if matched < 0.6:
            raise RuntimeError(f"alignement trop faible ({matched:.0%})")
        for i, t in enumerate(toks):
            if i in times:
                t["a"], t["b"] = times[i]
        # interpolation des trous
        known = [i for i in range(len(toks)) if "a" in toks[i]]
        for i, t in enumerate(toks):
            if "a" in t:
                continue
            prv = max([k for k in known if k < i], default=None)
            nxt = min([k for k in known if k > i], default=None)
            ta = toks[prv]["b"] if prv is not None else 0.0
            tb = toks[nxt]["a"] if nxt is not None else dur
            gap = [k for k in range(prv + 1 if prv is not None else 0, nxt if nxt is not None else len(toks))]
            j = gap.index(i)
            step = (tb - ta) / len(gap)
            t["a"], t["b"] = ta + j * step, ta + (j + 1) * step
    except Exception as e:
        print("repli librosa :", e)
        method = "librosa"
        toks = fallback(toks, a.wav)
    ph = []
    for i, txt in enumerate(phrases_of(ep["script"])):
        ws = [t for t in toks if t["phrase"] == i]
        ph.append({"i": i, "texte": txt, "a": round(ws[0]["a"], 3), "b": round(ws[-1]["b"], 3)})
    for t in toks:
        t["a"], t["b"] = round(t["a"], 3), round(t["b"], 3)
    json.dump({"methode": method, "duree_voix": round(dur, 3), "phrases": ph, "mots": toks},
              open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"{method} : {len(toks)} mots, {len(ph)} phrases, voix {dur:.2f}s, fin parole {ph[-1]['b']:.2f}s")


if __name__ == "__main__":
    main()
