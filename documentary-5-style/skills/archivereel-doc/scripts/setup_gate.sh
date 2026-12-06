#!/usr/bin/env bash
# archivereel setup_gate.sh — environment validator.
#
# Runs once at the start of a render session. Checks every dependency the
# plugin actually uses. Exits non-zero on the first fatal miss so the
# renderer never proceeds past a broken env.
#
# Usage: bash setup_gate.sh

set +e
PASS=0
FAIL=0
WARN=0

check() {
  local label="$1"; shift
  if "$@" >/dev/null 2>&1; then
    printf "  \033[32m✓\033[0m %s\n" "$label"
    PASS=$((PASS+1))
  else
    printf "  \033[31m✗\033[0m %s\n" "$label"
    FAIL=$((FAIL+1))
    return 1
  fi
}

soft_check() {
  local label="$1"; shift
  if "$@" >/dev/null 2>&1; then
    printf "  \033[32m✓\033[0m %s\n" "$label"
    PASS=$((PASS+1))
  else
    printf "  \033[33m•\033[0m %s   (optional — falls back automatically)\n" "$label"
    WARN=$((WARN+1))
  fi
}

printf "\n\033[1marchivereel setup gate\033[0m\n\n"

echo "Tools:"
check "python3"       command -v python3
check "ffmpeg"        command -v ffmpeg
check "ffprobe"       command -v ffprobe

echo ""
echo "Python packages:"
check "numpy"         python3 -c "import numpy"
check "opencv-python" python3 -c "import cv2"
check "Pillow"        python3 -c "from PIL import Image, ImageDraw, ImageFont, ImageFilter"
soft_check "faster-whisper (timing accuracy)"  python3 -c "import faster_whisper"

echo ""
echo "Fonts:"
MONO="/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf"
SERIF="/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
MONO_FALLBACK="/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"
SERIF_FALLBACK="/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
if [[ -f "$MONO" ]]; then
  printf "  \033[32m✓\033[0m FreeMono Bold (primary mono)\n"; PASS=$((PASS+1))
elif [[ -f "$MONO_FALLBACK" ]]; then
  printf "  \033[33m•\033[0m Liberation Mono Bold (fallback — recommend installing fonts-freefont-ttf)\n"
  WARN=$((WARN+1))
else
  printf "  \033[31m✗\033[0m no mono font found\n"; FAIL=$((FAIL+1))
fi
if [[ -f "$SERIF" ]]; then
  printf "  \033[32m✓\033[0m Caladea Bold (primary serif)\n"; PASS=$((PASS+1))
elif [[ -f "$SERIF_FALLBACK" ]]; then
  printf "  \033[33m•\033[0m Liberation Serif Bold (fallback — recommend installing fonts-crosextra-caladea)\n"
  WARN=$((WARN+1))
else
  printf "  \033[31m✗\033[0m no serif font found\n"; FAIL=$((FAIL+1))
fi

echo ""
echo "ffmpeg capabilities:"
if ffmpeg -hide_banner -filters 2>/dev/null | grep -q "loudnorm"; then
  printf "  \033[32m✓\033[0m loudnorm filter (needed for -14 LUFS master)\n"; PASS=$((PASS+1))
else
  printf "  \033[31m✗\033[0m loudnorm filter missing — mix_final will fail\n"; FAIL=$((FAIL+1))
fi
if ffmpeg -hide_banner -filters 2>/dev/null | grep -q "sidechaincompress"; then
  printf "  \033[32m✓\033[0m sidechaincompress filter (needed for voice-under-bed duck)\n"; PASS=$((PASS+1))
else
  printf "  \033[31m✗\033[0m sidechaincompress missing — mix_final will fail\n"; FAIL=$((FAIL+1))
fi
if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q "libx264"; then
  printf "  \033[32m✓\033[0m libx264 encoder\n"; PASS=$((PASS+1))
else
  printf "  \033[31m✗\033[0m libx264 missing — video output will fail\n"; FAIL=$((FAIL+1))
fi

echo ""
printf "Results: \033[32m%d passed\033[0m, \033[33m%d soft\033[0m, \033[31m%d failed\033[0m\n" "$PASS" "$WARN" "$FAIL"

if [[ "$FAIL" -gt 0 ]]; then
  echo ""
  echo "Missing required deps. On Debian/Ubuntu:"
  echo "  sudo apt install -y python3 python3-pip ffmpeg fonts-freefont-ttf fonts-crosextra-caladea fonts-liberation"
  echo "  pip3 install --upgrade numpy opencv-python Pillow"
  echo "  pip3 install faster-whisper   # optional — for best timing"
  exit 1
fi

echo ""
echo "Setup gate passed. Ready to render."
exit 0
