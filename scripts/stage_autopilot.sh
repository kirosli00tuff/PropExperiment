#!/usr/bin/env bash
# PropExperiment stage autopilot (V59, 2026-11-04).
#
# Runs from cron every 5 minutes and at boot. It uses no LLM and no credits.
# It keeps ONE CLI stage session alive and lean:
#   1. planned wipe: the lead created reports/stage_<id>_WIPE.ready -> fresh lead
#   2. usage limit: the idle pane shows a limit message -> fresh lead 2 minutes
#      after the reset time it shows (or every 30 min if the time is unreadable)
#   3. lost session (crash while the machine stays up): no tmux session -> fresh lead.
#      After a shutdown nothing resumes: the @reboot cron entry only touches PAUSE
#      (user, 2026-11-04); the planner removes PAUSE to resume.
#   4. finished: reports/E.<id>_RETURN.md exists and the pane is idle -> clear
#      the active stage and stop acting (the planner reviews and pushes)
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
LIMSEEN="$SD/limit_seen_$ID"
LASTRESTART="$SD/last_restart_$ID"

[ -f "$REPO/$PROMPT_FILE" ] || { log "$S: no prompt file $PROMPT_FILE"; exit 0; }

pane() { tmux capture-pane -p -t "$S" 2>/dev/null | grep -v '^[[:space:]]*$' | tail -12; }
pane_busy() { pane | grep -q 'esc to interrupt'; }
pane_limited() { pane | grep -qiE 'usage limit|limit reached|hit your limit|limit will reset|resets? (at )?[0-9]'; }

# Epoch seconds of the reset time shown in the pane ("resets 8pm",
# "resets at 3:30 AM (America/Vancouver)"), or 0 when it cannot be read.
reset_epoch() {
  local txt t tz e
  txt=$(pane | grep -iE 'reset' | tail -1)
  t=$(echo "$txt" | grep -oiE 'resets? (at )?[0-9]{1,2}(:[0-9]{2})? ?(am|pm)?' | tail -1 | sed -E 's/^[Rr]esets? (at )?//')
  [ -z "$t" ] && { echo 0; return; }
  tz=$(echo "$txt" | grep -oE '\(([A-Za-z]+/[A-Za-z_]+)\)' | tr -d '()' | tail -1)
  e=$(TZ="${tz:-$(cat /etc/timezone 2>/dev/null || echo UTC)}" date -d "$t" +%s 2>/dev/null || echo 0)
  [ "$e" -gt 0 ] && [ "$e" -lt "$(date +%s)" ] && e=$(( e + 86400 ))
  echo "$e"
}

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
  rm -f "$LIMSEEN"
  exit 0
fi

# 3. lost session
if ! tmux has-session -t "$S" 2>/dev/null; then
  restart "the session was lost, for example by a reboot"
  exit 0
fi

pane_busy && { rm -f "$LIMSEEN"; exit 0; }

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

# 2. usage limit: retry every 30 minutes
if pane_limited; then
  [ -f "$LIMSEEN" ] || { date +%s > "$LIMSEEN"; log "$S: usage limit seen"; exit 0; }
  last=$(cat "$LASTRESTART" 2>/dev/null || echo 0)
  nowe=$(date +%s)
  re=$(reset_epoch)
  if [ "$re" -gt 0 ] && [ "$re" -le $(( nowe + 43200 )) ]; then
    # known reset time: resume 2 minutes after it, once per reset
    if [ "$nowe" -ge $(( re + 120 )) ] && [ "$last" -lt "$re" ]; then
      restart "the usage limit reset"
    elif [ ! -f "$SD/reset_logged_$re" ]; then
      touch "$SD/reset_logged_$re"; log "$S: usage limit; resume planned for $(date -d @$(( re + 120 )) '+%H:%M %Z')"
    fi
  elif [ $(( nowe - last )) -ge 1800 ] && [ $(( nowe - $(cat "$LIMSEEN") )) -ge 1800 ]; then
    restart "the last session stopped at a usage limit"   # reset time unreadable: retry every 30 min
  fi
  exit 0
fi
rm -f "$LIMSEEN"

# 5. stall: pane idle and unchanged for 90 min, no stage job running, no stage
#    file written for 30 min, and no restart in the last 3 hours
H=$(pane | md5sum | cut -c1-32)
PH="$SD/pane_hash_$ID"
if [ "$(cut -d' ' -f1 "$PH" 2>/dev/null)" != "$H" ]; then
  echo "$H $(date +%s)" > "$PH"; exit 0
fi
since=$(cut -d' ' -f2 "$PH")
idle=$(( $(date +%s) - since ))
last=$(cat "$LASTRESTART" 2>/dev/null || echo 0)
jobs=$(pgrep -af "python|uv run" | grep -i "stage_${ID}" | grep -v pgrep | wc -l)
recent=$(find "$REPO/reports" -maxdepth 6 -path "*stage_${ID}*" -newermt '30 minutes ago' -type f 2>/dev/null | head -1)
if [ "$idle" -ge 5400 ] && [ "$jobs" -eq 0 ] && [ -z "$recent" ] && [ $(( $(date +%s) - last )) -ge 10800 ]; then
  restart "the lead was idle for 90 minutes with no job or file activity"
fi
exit 0
