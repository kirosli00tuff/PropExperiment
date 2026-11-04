#!/usr/bin/env bash
# PropExperiment stage viewer (V59). Keeps one terminal window attached to the
# active stage's tmux session. When the autopilot replaces the session (wipe,
# usage-limit resume, reboot), the window re-attaches within 5 seconds.
# Started at login by ~/.config/autostart/propexp-stage-viewer.desktop.
# Detach (Ctrl-b d) re-attaches after 5 s; close the window to stop viewing.
# Viewing only: the autopilot works the same with or without this window.
SD="$HOME/.local/state/propexp"
mkdir -p "$SD"
exec 8>"$SD/viewer.lock"
flock -n 8 || { echo "A stage viewer window is already open."; sleep 3; exit 0; }
while true; do
  ID=$(tr -d '[:space:]' < "$SD/active_stage" 2>/dev/null)
  if [ -n "$ID" ] && tmux has-session -t "stage-$ID" 2>/dev/null; then
    printf '\033]0;stage-%s\007' "$ID"
    tmux attach -t "stage-$ID"
    clear
  else
    clear; echo "$(date '+%H:%M') No active stage session (active stage: ${ID:-none}). Waiting..."
  fi
  sleep 5
done
