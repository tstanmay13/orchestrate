#!/usr/bin/env bash
# Lists lessons that are not yet addressed or dropped.
# A lesson is a top-level "- " bullet; its indented lines belong to it.
# It is closed once it contains "Status: addressed" or "Status: dropped".
# Usage: lessons-open.sh [lessons.md ...]   (default: every run's lessons.md)
set -euo pipefail

root="${ORCHESTRATE_STATE_ROOT:-$HOME/.config/agent-orchestrate}"
if (($# == 0)); then
  set -- "$root"/runs/*/lessons.md
fi

awk '
  function flush() {
    if (text != "" && text !~ /Status: (addressed|dropped)/) {
      print FILENAME_PREV ":" start ": " substr(text, 1, 160)
    }
    text = ""
  }
  FNR == 1 { flush(); FILENAME_PREV = FILENAME }
  /^- / { flush(); start = FNR; text = $0; next }
  /^[ \t]+[^ \t]/ && text != "" { text = text " " $0; next }
  { flush() }
  END { flush() }
' "$@"
