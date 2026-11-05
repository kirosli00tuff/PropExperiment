#!/usr/bin/env bash
# PropExperiment stage autopilot (V59, 2026-11-04).
#
# Runs from cron every 5 minutes and at boot. It uses no LLM and no credits.
# It does one thing (user, 2026-11-04): the planned context wipe.
#   1. the lead created reports/stage_<id>_WIPE.ready, or its STATE file's last
#      "READY FOR WIPE <time>" line comes after its last restart line, and the
#      pane is idle -> kill the session and start a fresh lead
#   2. finished: reports/E.<id>_RETURN.md exists and the pane is idle -> clear
#      the active stage and stop acting (the planner reviews and pushes)
# It does NOT resume after a usage limit, a lost session or a shutdown (the
# @reboot cron entry only touches PAUSE). Those resumes are the planner's,
# on the user's word.
# It never kills a python or uv job, never reads .env, never pushes, never
# touches any tmux session other than stage-<id>.
#
# Active stage: ~/.local/state/propexp/active_stage holds one id such as e36.
# The planner writes it at launch. Empty or missing file: do nothing.
# Pause: touch ~/.local/state/propexp/PAUSE (the autopilot then does nothing).
# Log: ~/.local/state/propexp/autopilot.log

set -u
REPO=/home/kiros-li/Documents/GitHub/PropExperiment
SD="$HOME/.local/state/propexp"
LOG="$SD/autopilot.log"
CLAUDE="$HOME/.local/bin/claude"
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
export TERM=xterm-256color
mkdir -p "$SD"

# Lock fd 9 is closed for tmux (9>&-): a tmux server that inherits it would
# hold the lock forever and block every later run (bug found 2026-11-04).
exec 9>"$SD/lock.v2"
flock -w 30 9 || { echo "$(date '+%Y-%m-%d %H:%M %Z') lock busy, run skipped" >> "$LOG"; exit 0; }

now() { date '+%Y-%m-%d %H:%M %Z'; }
log() { echo "$(now) $*" >> "$LOG"; }

[ -f "$SD/PAUSE" ] && exit 0
ID=$(tr -d '[:space:]' < "$SD/active_stage" 2>/dev/null || true)
[ -z "$ID" ] && exit 0
case "$ID" in e[0-9]*) ;; *) log "bad stage id '$ID'"; exit 0 ;; esac

S="stage-$ID"
NUM="${ID#e}"                                   # 36, 32b
STATE="$REPO/reports/stage_${ID}_STATE.md"
PROMPT_FILE="docs/prompts/STAGE_E.${NUM}.md"
RETURN="$REPO/reports/E.${NUM}_RETURN.md"
MARK="$REPO/reports/stage_${ID}_WIPE.ready"
LASTRESTART="$SD/last_restart_$ID"

[ -f "$REPO/$PROMPT_FILE" ] || { log "$S: no prompt file $PROMPT_FILE"; exit 0; }

pane() { tmux capture-pane -p -t "$S" 2>/dev/null | grep -v '^[[:space:]]*$' | tail -12; }
pane_busy() { pane | grep -q 'esc to interrupt'; }
restart() {   # $1 = reason
  local reason="$1"
  tmux kill-session -t "$S" 2>/dev/null
  sleep 3
  tmux new-session -d -s "$S" -c "$REPO" "bash -i" 9>&- || { log "$S: tmux start failed"; return 1; }
  sleep 2
  tmux send-keys -t "$S" "$CLAUDE --dangerously-skip-permissions --model opus --effort max" Enter
  local i
  for i in $(seq 1 30); do            # wait up to 60 s for the input prompt
    sleep 2
    tmux capture-pane -p -t "$S" | grep -q '❯' && break
  done
  sleep 2
  tmux send-keys -t "$S" "Read the newest RESUME HERE section of reports/stage_${ID}_STATE.md and every STATE line after it, then the parts of ${PROMPT_FILE} it points to, and continue Stage E.${NUM} as a fresh lead (reason: ${reason}). Earlier workers cannot be messaged: re-spawn any unfinished worker from its brief on disk. A detached job that is still running is checked from disk and never started twice. Do not redo finished work. Follow V59 and the credit rules in CLAUDE.md. Run unattended."
  sleep 1
  tmux send-keys -t "$S" Enter
  date +%s > "$LASTRESTART"
  [ -f "$STATE" ] && echo "- $(date '+%H:%M %Z %Y-%m-%d') Autopilot restarted the lead (fresh session; ${reason})." >> "$STATE"
  log "$S: restarted ($reason)"
}

# 4. finished
if [ -f "$RETURN" ] && ! pane_busy; then
  log "$S: return file present and pane idle; stage treated as finished; active stage cleared"
  : > "$SD/active_stage"
  exit 0
fi

# No session: nothing to wipe. A lost session is never restarted (user, 2026-11-04).
tmux has-session -t "$S" 2>/dev/null || exit 0

pane_busy && exit 0

# 1. planned wipe
if [ -f "$MARK" ]; then
  mv "$MARK" "$MARK.done.$(date +%Y%m%d%H%M)"
  restart "planned context wipe"
  exit 0
fi

# 1b. planned wipe recorded only in the STATE file: its last "READY FOR WIPE"
#     line comes after its last restart line
if [ -f "$STATE" ]; then
  rw=$(grep -nE 'READY FOR WIPE [0-9]' "$STATE" | tail -1 | cut -d: -f1)
  rs=$(grep -nE '(Autopilot|Planner|Wipe watcher) restarted the lead' "$STATE" | tail -1 | cut -d: -f1)
  if [ -n "$rw" ] && [ "$rw" -gt "${rs:-0}" ]; then
    restart "planned context wipe (READY FOR WIPE line in STATE)"
    exit 0
  fi
fi

exit 0
