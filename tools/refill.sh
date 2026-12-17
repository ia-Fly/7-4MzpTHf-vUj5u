#!/bin/bash
# Recharge de la file fun facts : si elle passe sous SEUIL, Claude Code (sans écran) écrit des scénarios vérifiés
# jusqu'à CIBLE, par lots de LOT. Seuls les brouillons qui passent tools/queue_check.py entrent dans la file.
# AJOUT=60 : ajoute 60 scénarios quel que soit le niveau (lancement hebdomadaire du mercredi soir).
# Consigne : formats/funfacts/REFILL.md. Journal : ~/studio-local/logs/refill.log. Pause : ~/studio-local/PAUSE
set -u
SEUIL=${SEUIL:-20}; CIBLE=${CIBLE:-60}; LOT=${LOT:-12}; MAXLOTS=${MAXLOTS:-6}
S=~/studio-local; REPO=$S/repo; F=$REPO/formats/funfacts/file; B=$F/brouillons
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

git_l pull -q --rebase --autostash origin studio || log "⚠ git pull a échoué"
n=$(python3 tools/queue_check.py --count)
[ "$n" -lt "$SEUIL" ] && touch "$MARK"
if [ -n "${AJOUT:-}" ]; then CIBLE=$(( n + AJOUT )); touch "$MARK"; log "ajout hebdo : +$AJOUT (cible $CIBLE)"; fi
[ -e "$MARK" ] || { log "file : $n scénarios, rien à faire"; exit 0; }

for ((i=1; i<=MAXLOTS; i++)); do
  n=$(python3 tools/queue_check.py --count)
  if [ "$n" -ge "$CIBLE" ]; then rm -f "$MARK"; log "file pleine ($n)"; break; fi
  k=$(( CIBLE - n )); [ "$k" -gt "$LOT" ] && k=$LOT
  log "lot $i : file $n → écriture de $k scénarios"
  sed "s/{{N}}/$k/g" formats/funfacts/REFILL.md > "$S/logs/refill_prompt.md"
  timeout 3h claude -p "$(cat "$S/logs/refill_prompt.md")" \
    --allowedTools "Read" "Glob" "Grep" "WebSearch" "WebFetch" \
      "Edit(formats/funfacts/file/brouillons/**)" \
      "Bash(tools/source_grab.sh:*)" "Bash(python3 tools/queue_check.py:*)" "Bash(ls:*)" "Bash(jq:*)" \
    >> "$S/logs/refill_claude.log" 2>&1 || log "⚠ claude a terminé en erreur (code $?)"
  ok=0; ko=0
  for f in "$B"/*.json; do
    [ -e "$f" ] || continue
    if python3 tools/queue_check.py "$f" >/dev/null 2>&1; then mv "$f" "$F/"; ok=$((ok+1)); else rm -f "$f"; ko=$((ko+1)); fi
  done
  log "lot $i : $ok ajoutés, $ko écartés"
  if [ "$ok" -gt 0 ]; then
    flock 9
    git add formats/funfacts/file/*.json && git commit -q -m "Fun facts : +$ok scénarios vérifiés dans la file (recharge auto)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && { git push -q origin studio || { git pull -q --rebase origin studio && git push -q origin studio; } || log "⚠ push échoué"; }
    flock -u 9
  fi
  [ "$ok" -eq 0 ] && { log "lot sans résultat, arrêt"; break; }
done
log "fin : file $(python3 tools/queue_check.py --count) scénarios"
