# Pipeline local fun facts : make episode N=05
#   voix (tts_local) -> calage (align) -> chronologie -> rendu (Chromium) -> mixage -> assemblage -> contrôles
# Chaque étape ne se relance que si ses entrées ont changé. `make clean N=05` efface build/.
N      ?= 05
EP     := ep$(N)
B      := $(EP)/build
STUDIO := $(HOME)/studio-local
PY     := $(STUDIO)/venvs/studio/bin/python
ENG    := engine
REPO   := ../..
MUSIC  ?= score.mp3
export ASR_DIR := $(STUDIO)/cache/asr

.PHONY: episode voix rendu check clean images
.DELETE_ON_ERROR:

episode: $(B)/final.mp4 check

voix: $(B)/voix.wav

$(B)/voix.wav: $(EP)/episode.json
	@mkdir -p $(B)
	$(PY) $(REPO)/tools/tts_local.py $< $@

$(B)/timing.json: $(B)/voix.wav $(EP)/episode.json
	$(PY) $(ENG)/align.py $(EP)/episode.json $< $@

$(B)/timeline.json: $(EP)/episode.json $(B)/timing.json $(ENG)/build_timeline.py
	$(PY) $(ENG)/build_timeline.py $(EP)/episode.json $(B)/timing.json $@

$(B)/video.mp4: $(B)/timeline.json $(ENG)/scene.js $(ENG)/scenes.js $(ENG)/scene.html $(ENG)/style.css $(ENG)/montages.css
	$(PY) $(ENG)/render.py $< $@

$(B)/mix.wav: $(B)/timeline.json $(B)/voix.wav $(MUSIC)
	OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 $(PY) $(ENG)/mix.py $(B)/timeline.json $(B)/voix.wav $@ --music $(MUSIC) --voice-only $(B)/voix_seule.wav

$(B)/final.mp4: $(B)/video.mp4 $(B)/mix.wav
	ffmpeg -v error -y -i $(B)/video.mp4 -i $(B)/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart $@
	ffmpeg -v error -y -ss 0.5 -i $@ -frames:v 1 -q:v 2 $(B)/couverture.jpg
	@echo "vidéo : $(CURDIR)/$@"

check: $(B)/final.mp4
	$(PY) $(REPO)/tools/check_video.py $< $(B)/planche.jpg
	$(PY) $(REPO)/tools/loop_check.py $<
	$(PY) $(REPO)/tools/asr_check.py $(B)/voix_seule.wav "$$($(PY) -c 'import json,sys;sys.path.insert(0,"$(ENG)");from script_utils import clean;print(clean(json.load(open("$(EP)/episode.json"))["script"]))')" --lang fr | tee $(B)/asr_voix.txt
	$(PY) $(REPO)/tools/asr_check.py $< "$$($(PY) -c 'import json,sys;sys.path.insert(0,"$(ENG)");from script_utils import clean;print(clean(json.load(open("$(EP)/episode.json"))["script"]))')" --lang fr | tee $(B)/asr_mp4.txt

images: $(B)/timeline.json
	$(PY) $(ENG)/render.py $< $(B)/cle --frames $(T)

clean:
	rm -rf $(B)
