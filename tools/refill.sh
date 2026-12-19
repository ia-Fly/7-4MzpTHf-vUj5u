#!/bin/bash
# Recharge de la file fun facts : quand elle passe sous SEUIL (20), Claude Code (sans écran) écrit PAS (20) scénarios vérifiés,
# par lots de LOT. Seuls les brouillons qui passent tools/queue_check.py entrent dans la file. Une recharge coupée reprend au passage suivant.
# AJOUT=N : ajoute N scénarios quel que soit le niveau (à la main ; l'ajout de 60 du mercredi est supprimé depuis le 19/12/2026).
# « psycho » (1 vidéo sur 3 dès le 30/12/2026) : sous 5 en file, +10 ; sous 12, le lot est écrit entièrement en psycho.
# ARRÊT DÉFINITIF à MAX (1000) scénarios acceptés au total : compteur = formats/funfacts/file/registre.tsv (1 ligne / scénario).
# Jamais deux fois le même sujet : liste complète des sujets donnée à l'agent + contrôle de similarité dans queue_check.py.
# Consigne : formats/funfacts/REFILL.md. Journal : ~/studio-local/logs/refill.log. Pause : ~/studio-local/PAUSE
set -u
SEUIL=${SEUIL:-20}; PAS=${PAS:-20}; LOT=${LOT:-12}; MAXLOTS=${MAXLOTS:-6}; MAX=${MAX:-1000}
S=~/studio-local; REPO=$S/repo; F=$REPO/formats/funfacts/file; B=$F/brouillons; REG=$F/registre.tsv
MARK=$S/.refill_en_cours; LOG=$S/logs/refill.log
mkdir -p "$S/logs" "$B"; cd "$REPO" || exit 1
log(){ echo "$(TZ=Europe/Paris date '+%F %T') $*" | tee -a "$LOG"; }
exec 8>"$S/.refill.lock"
if [ -n "${AJOUT:-}" ]; then flock 8; else flock -n 8 || { log "déjà en cours"; exit 0; }; fi
exec 9>"$S/.auto_run_git.lock"
git_l(){ flock 9; git "$@"; local r=$?; flock -u 9; return $r; }
[ -e "$S/PAUSE" ] && { log "en pause"; exit 0; }
export PATH="$HOME/.local/bin:$PATH"
[ -r ~/.config/claude-refill.env ] && { set -a; . ~/.config/claude-refill.env; set +a; }   # CLAUDE_CODE_OAUTH_TOKEN (claude setup-token)
psycho(){ grep -lE '"categorie": *"psycho"' "$F"/*.json 2>/dev/null | grep -c .; }
total(){ [ -f "$REG" ] && grep -c . "$REG" || echo 0; }

git_l pull -q --rebase --autostash origin studio || log "⚠ git pull a échoué"
python3 - "$REG" <<'PY'        # rattrapage : tout scénario de la file absent du registre y est inscrit (compte pour les 1000)
import json, glob, sys, datetime as d
reg = sys.argv[1]
try: known = {l.split("\t")[1] for l in open(reg) if l.strip()}
except FileNotFoundError: known = set()
with open(reg, "a") as f:
    for p in sorted(glob.glob("formats/funfacts/file/*.json")):
        e = json.load(open(p))
        if e.get("id") and e["id"] not in known:
            print(d.date.today().isoformat(), e["id"], e.get("categorie", ""), e.get("titre", ""), sep="\t", file=f)
PY
if [ "$(total)" -ge "$MAX" ]; then rm -f "$MARK"; log "STOP : $MAX scénarios atteints, plus aucune écriture"; exit 0; fi
n=$(python3 tools/queue_check.py --count)
[ "$n" -lt "$SEUIL" ] && [ ! -s "$MARK" ] && echo $(( n + PAS )) > "$MARK"     # le repère garde la cible jusqu'à la fin de la recharge
[ "$(psycho)" -lt 5 ] && [ ! -s "$MARK" ] && echo $(( n + 10 )) > "$MARK"
if [ -n "${AJOUT:-}" ]; then echo $(( n + AJOUT )) > "$MARK"; log "ajout demandé : +$AJOUT"; fi
[ -e "$MARK" ] || { log "file : $n scénarios, rien à faire"; exit 0; }
CIBLE=$(cat "$MARK"); log "recharge : file $n → cible $CIBLE"

for ((i=1; i<=MAXLOTS; i++)); do
  n=$(python3 tools/queue_check.py --count); t=$(total)
  if [ "$t" -ge "$MAX" ]; then rm -f "$MARK"; log "STOP : $MAX scénarios atteints"; break; fi
  if [ "$n" -ge "$CIBLE" ]; then rm -f "$MARK"; log "recharge terminée ($n)"; break; fi
  k=$(( CIBLE - n )); [ "$k" -gt "$LOT" ] && k=$LOT; [ "$k" -gt $(( MAX - t )) ] && k=$(( MAX - t ))
  log "lot $i : file $n, total $t/$MAX → écriture de $k scénarios"
  { sed "s/{{N}}/$k/g" formats/funfacts/REFILL.md
    [ "$(psycho)" -lt 12 ] && { echo; echo "## Ce lot : les $k scénarios sont TOUS en catégorie psycho (remplace la répartition du §2). Varie : couple, amitié, cerveau, argent."; }
    echo; echo "## Sujets qui existent déjà : n'en refais AUCUN, même reformulé, même sous un autre angle"
    python3 - <<'PY'
import json, glob
for p in sorted(glob.glob("formats/funfacts/file/*.json") + glob.glob("formats/funfacts/file/publies/*.json")
                + glob.glob("formats/funfacts/file/rejetes/*.json") + glob.glob("formats/funfacts/ep*/episode.json")):
    try: e = json.load(open(p)); print(f"- {e.get('titre') or e.get('id')}")
    except Exception: pass
PY
    echo; echo "## Résultats réels de nos Reels (plus de 48 h) : inspire-toi des premiers, évite le style des derniers"
    timeout 300 python3 tools/ig_stats.py --resume 2>/dev/null || echo "(statistiques indisponibles)"
    timeout 300 python3 tools/bilan.py --consigne 2>/dev/null || true
  } > "$S/logs/refill_prompt.md"
  timeout 3h claude -p "$(cat "$S/logs/refill_prompt.md")" \
    --allowedTools "Read" "Glob" "Grep" "WebSearch" "WebFetch" \
      "Edit(formats/funfacts/file/brouillons/**)" \
      "Bash(tools/source_grab.sh:*)" "Bash(python3 tools/queue_check.py:*)" "Bash(ls:*)" "Bash(jq:*)" \
    >> "$S/logs/refill_claude.log" 2>&1 || log "⚠ claude a terminé en erreur (code $?)"
  ok=0; ko=0
  for f in "$B"/*.json; do
    [ -e "$f" ] || continue
    if [ "$(total)" -lt "$MAX" ] && python3 tools/queue_check.py "$f" >/dev/null 2>&1; then
      mv "$f" "$F/"; ok=$((ok+1))
      python3 -c "import json,sys,datetime as d;e=json.load(open(sys.argv[1]));print(d.date.today().isoformat(),e['id'],e['categorie'],e['titre'],sep='\t')" "$F/$(basename "$f")" >> "$REG"
    else rm -f "$f"; ko=$((ko+1)); fi
  done
  log "lot $i : $ok ajoutés, $ko écartés (total $(total)/$MAX)"
  if [ "$ok" -gt 0 ]; then
    flock 9
    git add formats/funfacts/file/*.json "$REG" && git commit -q -m "Fun facts : +$ok scénarios vérifiés dans la file (recharge auto, total $(total)/$MAX)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && { git push -q origin studio || { git pull -q --rebase origin studio && git push -q origin studio; } || log "⚠ push échoué"; }
    flock -u 9
  fi
  [ "$ok" -eq 0 ] && { log "lot sans résultat, arrêt"; break; }
done
log "fin : file $(python3 tools/queue_check.py --count) scénarios, total $(total)/$MAX"
