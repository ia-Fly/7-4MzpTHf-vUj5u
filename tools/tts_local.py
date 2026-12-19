#!/usr/bin/env python3
"""Voix locale : script -> WAV 48 kHz (meilleure prise par phrase, recollée et post-traitée).

  python3 tools/tts_local.py EPISODE.json OUT.wav [--engine elevenlabs|chatterbox|qwen] [--voix homme|femme] [--takes 6]
          [--ref voix/ref_matis.wav] [--ref-text "..."] [--set k=v ...] [--tempo 1.0] [--pause 0.28]

  --voix    voix de la banque ~/studio-local/voix/banque/voix.json (sinon champ "voix" de l'épisode, sinon TTS_VOIX).
            Chaque voix a un identifiant ElevenLabs ET une référence locale : même timbre avec les deux moteurs.
  elevenlabs : si l'API est indisponible (crédits épuisés, pas de clé, réseau), relève automatique par TTS_SECOURS (qwen).
  --set     réglages du moteur (expressivité…) : chatterbox exaggeration=0.6 cfg_weight=0.4 temperature=0.8 ;
            qwen temperature=0.7 (ou instruct="..." en voix intégrée)
  --tempo   débit final (ffmpeg atempo, sans changer la hauteur), ex. 1.05
Cache : ~/studio-local/cache/tts/<moteur>/<empreinte phrase+réglages+référence>/t<k>.wav — jamais de régénération à l'identique.
Défauts lus dans ~/studio-local/voix.env (TTS_ENGINE, TTS_SECOURS, TTS_VOIX, TTS_TAKES, TTS_REF, TTS_REF_TEXT, TTS_SET, TTS_TEMPO).
Les moteurs tournent dans leurs venvs (~/studio-local/venvs/<moteur>), la sélection dans venvs/chatterbox (Whisper + resemblyzer).
"""
import argparse, hashlib, json, os, shlex, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "formats/funfacts/engine"))
from script_utils import phrases_of  # noqa: E402
import tts_eleven  # noqa: E402

STUDIO = Path.home() / "studio-local"
VENV = {"chatterbox": "chatterbox", "qwen": "qwen3tts"}


def envfile():
    d = {}
    f = STUDIO / "voix.env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                d[k.strip()] = v.strip().strip('"')
    return d


def eleven(ep, phrases, voix, sel, out):
    """Une seule prise de tout le script (intonation continue), puis mêmes contrôles et post-traitement qu'en local."""
    texte = tts_eleven.jouer(phrases)
    h = hashlib.sha256(json.dumps([texte, voix["voice_id"], "eleven_v4"], ensure_ascii=False).encode()).hexdigest()[:16]
    mp3 = STUDIO / "cache/tts/elevenlabs" / h / "t0.mp3"
    if not mp3.exists():
        tts_eleven.genere(texte, voix["voice_id"], mp3, episode=f"funfacts-{ep.get('id', '?')}")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td); (td / "takes").mkdir()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(td / "takes/s00_t0.wav")], check=True)
        json.dump([" ".join(phrases)], open(td / "p.json", "w"), ensure_ascii=False)
        subprocess.run([str(STUDIO / "venvs/chatterbox/bin/python"), str(sel), str(td / "p.json"), str(td / "takes"), str(td / "v.wav")], check=True)
        rep = json.load(open(td / "v.json"))
        if rep["wer_global"] > 0.15:
            raise tts_eleven.Indispo(f"prise mal comprise (WER {rep['wer_global']})")
        rep["moteur"] = "elevenlabs"
        shutil.copy(td / "v.wav", out)
        json.dump(rep, open(Path(out).with_suffix(".json"), "w"), ensure_ascii=False, indent=1)
    print(f"voix OK (ElevenLabs) : {out}  WER global {rep['wer_global']}  durée {rep['duree']} s")


def main():
    E = envfile()
    ap = argparse.ArgumentParser()
    ap.add_argument("episode"); ap.add_argument("out")
    ap.add_argument("--engine", default=E.get("TTS_ENGINE", "chatterbox"))
    ap.add_argument("--voix")
    ap.add_argument("--takes", type=int, default=int(E.get("TTS_TAKES", 6)))
    ap.add_argument("--ref", default=E.get("TTS_REF"))
    ap.add_argument("--ref-text", default=E.get("TTS_REF_TEXT"))
    ap.add_argument("--set", nargs="*", default=shlex.split(E.get("TTS_SET", "")))
    ap.add_argument("--tempo", type=float, default=float(E.get("TTS_TEMPO", 1.0)))
    ap.add_argument("--pause", type=float, default=0.28)
    a = ap.parse_args()
    ep = json.load(open(a.episode))
    phrases = phrases_of(ep["script"])
    sel = HERE / "tts_select.py" if (HERE / "tts_select.py").exists() else STUDIO / "tools/tts_select.py"
    nom = a.voix or ep.get("voix") or E.get("TTS_VOIX")
    voix = None
    if nom:
        banque = json.load(open(STUDIO / "voix/banque/voix.json"))
        if nom not in banque:
            sys.exit(f"voix inconnue : {nom} (banque : {', '.join(banque)})")
        voix = banque[nom]
        a.ref, a.ref_text = str(STUDIO / "voix/banque" / voix["ref"]), voix["ref_text"]
    if a.engine == "elevenlabs":
        if not voix:
            sys.exit("elevenlabs : choisir une voix de la banque (--voix ou TTS_VOIX)")
        try:
            return eleven(ep, phrases, voix, sel, a.out)
        except tts_eleven.Indispo as e:
            a.engine = E.get("TTS_SECOURS", "qwen")
            print(f"ElevenLabs indisponible ({e}) -> relève locale {a.engine}, même voix « {nom} »", flush=True)
    if a.ref:
        a.ref = str(Path(os.path.expanduser(a.ref)).resolve())
        if not Path(a.ref).exists():
            sys.exit(f"voix de référence absente : {a.ref}")
    refsig = hashlib.sha256(Path(a.ref).read_bytes()).hexdigest()[:12] if a.ref else "integree"
    cache = STUDIO / "cache/tts" / a.engine
    py = STUDIO / "venvs" / VENV[a.engine] / "bin/python"
    gen = HERE / "tts_gen.py" if (HERE / "tts_gen.py").exists() else STUDIO / "tools/tts_gen.py"
    keys = []
    for p in phrases:
        h = hashlib.sha256(json.dumps([p, a.engine, sorted(a.set or []), refsig, a.ref_text], ensure_ascii=False).encode()).hexdigest()[:16]
        keys.append(cache / h)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        todo = [i for i, k in enumerate(keys) if len(list(k.glob("t*.wav"))) < a.takes]
        if todo:
            json.dump([phrases[i] for i in todo], open(td / "todo.json", "w"), ensure_ascii=False)
            cmd = [str(py), str(gen), a.engine, str(td / "todo.json"), str(td / "gen"), "--takes", str(a.takes)]
            if a.ref: cmd += ["--ref", a.ref]
            if a.ref_text: cmd += ["--ref-text", a.ref_text]
            if a.set: cmd += ["--set", *a.set]
            print(f"voix : {len(todo)}/{len(phrases)} phrases à générer ({a.engine}, {a.takes} prises)", flush=True)
            subprocess.run(cmd, check=True)
            for j, i in enumerate(todo):
                keys[i].mkdir(parents=True, exist_ok=True)
                (keys[i] / "texte.txt").write_text(phrases[i])
                for f in (td / "gen").glob(f"s{j:02d}_t*.wav"):
                    shutil.move(str(f), keys[i] / f.name.split("_", 1)[1])
        takes = td / "takes"; takes.mkdir()
        for i, k in enumerate(keys):
            for f in sorted(k.glob("t*.wav"))[: a.takes]:
                os.symlink(f, takes / f"s{i:02d}_{f.name}")
        json.dump(phrases, open(td / "phrases.json", "w"), ensure_ascii=False)
        raw = td / "voix.wav"
        cmd = [str(STUDIO / "venvs/chatterbox/bin/python"), str(sel), str(td / "phrases.json"), str(takes), str(raw), "--pause", str(a.pause)]
        if a.ref: cmd += ["--ref", a.ref]
        subprocess.run(cmd, check=True)
        if abs(a.tempo - 1.0) > 1e-3:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"atempo={a.tempo}", "-ar", "48000", a.out], check=True)
        else:
            shutil.copy(raw, a.out)
        rep = json.load(open(raw.with_suffix(".json")))
        json.dump(rep, open(Path(a.out).with_suffix(".json"), "w"), ensure_ascii=False, indent=1)
        print(f"voix OK : {a.out}  WER global {rep['wer_global']}  durée {rep['duree']} s")
        if any(not p["parfaite"] for p in rep["phrases"]):
            bad = [p["i"] for p in rep["phrases"] if not p["parfaite"]]
            print(f"ATTENTION : aucune prise parfaite pour les phrases {bad}")


if __name__ == "__main__":
    main()
