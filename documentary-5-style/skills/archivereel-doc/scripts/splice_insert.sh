#!/usr/bin/env bash
# archivereel splice_insert.sh — replace a frame range in board.mp4 with insert.mp4.
#
# Usage: splice_insert.sh board.mp4 insert.mp4 start_frame end_frame out.mp4
#
# insert.mp4 must match board.mp4 in resolution and framerate.
# Encodes H.264 at master quality (CRF 18) — final delivery pass is mix_final.sh.

set -euo pipefail

if [[ $# -ne 5 ]]; then
  echo "Usage: splice_insert.sh board.mp4 insert.mp4 start_frame end_frame out.mp4" >&2
  exit 2
fi

BOARD="$1"
INSERT="$2"
START="$3"
END="$4"
OUT="$5"

[[ -f "$BOARD" ]]  || { echo "ERROR: missing: $BOARD" >&2; exit 1; }
[[ -f "$INSERT" ]] || { echo "ERROR: missing: $INSERT" >&2; exit 1; }

ffmpeg -loglevel error -y \
  -i "$BOARD" -i "$INSERT" \
  -filter_complex "\
    [0:v]trim=end_frame=${START},setpts=PTS-STARTPTS[pre]; \
    [0:v]trim=start_frame=${END},setpts=PTS-STARTPTS[post]; \
    [pre][1:v][post]concat=n=3:v=1[v]" \
  -map "[v]" \
  -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p \
  "$OUT"

echo "Spliced frames ${START}-${END} of $BOARD with $INSERT -> $OUT"
