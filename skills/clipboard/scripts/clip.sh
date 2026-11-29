#!/usr/bin/env bash
# Put a drafted message on the macOS clipboard.
#
# Usage: clip.sh TEXT_FILE [HTML_FILE]
#   TEXT_FILE  plain-text version. Always required. This is what Messages,
#              Slack, RingCentral, Terminal and plain fields paste.
#   HTML_FILE  optional rich version. Gmail and other rich editors paste this
#              one, so bold headings and link text survive.
#
# Env: CLIP_PASTEBOARD=<name> writes to a private named pasteboard instead of
#      the real clipboard. Used for testing without clobbering the user's copy.
#
# Exit codes: 0 copied and verified, 2 bad input, 3 no macOS clipboard here,
#             1 the copy or the read-back failed.
set -euo pipefail

text_file="${1:-}"
html_file="${2:-}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "$text_file" || ! -f "$text_file" ]]; then
  echo "clip.sh: text file not found: ${text_file:-<none given>}" >&2
  exit 2
fi
if [[ -n "$html_file" && ! -f "$html_file" ]]; then
  echo "clip.sh: html file not found: $html_file" >&2
  exit 2
fi
if ! command -v osascript >/dev/null 2>&1; then
  echo "clip.sh: no macOS clipboard in this session (osascript not found)" >&2
  exit 3
fi

osascript -l JavaScript "$here/clip.js" "${CLIP_PASTEBOARD:-}" "$text_file" "$html_file"
