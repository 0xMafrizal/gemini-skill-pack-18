#!/usr/bin/env bash
# archivereel mix_final.sh — duck the bed under the voice, loudnorm to -14 LUFS.
#
# Usage: mix_final.sh board.mp4 voice.(mp3|wav) bed.wav final.mp4
#
# Uses a sidechain compressor to lower the bed whenever the voice speaks,
# then runs loudnorm at YouTube's reference level (-14 LUFS, -1.5 dBTP).
# Encodes H.264 at CRF 24 (shareable, around 90 MB per 90 sec at 1080p).

set -euo pipefail

if [[ $# -ne 4 ]]; then
  echo "Usage: mix_final.sh board.mp4 voice.(mp3|wav) bed.wav final.mp4" >&2
  exit 2
fi

BOARD="$1"
VOICE="$2"
BED="$3"
OUT="$4"

for f in "$BOARD" "$VOICE" "$BED"; do
  [[ -f "$f" ]] || { echo "ERROR: missing input: $f" >&2; exit 1; }
done

ffmpeg -loglevel error -y \
  -i "$BOARD" -i "$VOICE" -i "$BED" \
  -filter_complex "\
    [1:a]aresample=48000,asplit=2[voice_a][voice_b]; \
    [2:a]aformat=channel_layouts=mono[bed_m]; \
    [bed_m][voice_a]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[bed_ducked]; \
    [bed_ducked][voice_b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[mix]" \
  -map 0:v -map "[mix]" \
  -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -movflags +faststart \
  "$OUT"

echo "Wrote $OUT"
