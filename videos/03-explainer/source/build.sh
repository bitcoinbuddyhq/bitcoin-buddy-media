#!/bin/bash
# Makes the video again from this folder. ../README.md lists what to install first.
set -euo pipefail
cd "$(dirname "$0")"
: "${CHROME:?Set CHROME to the path of a chrome-headless-shell or Chrome program}"
: "${KOKORO:?Set KOKORO to the folder that holds model.onnx, tokenizer.json and voices/}"
PY=${PYTHON:-python3}
rm -rf build
mkdir -p build/voice build/film

echo "1/4 voices"
"$PY" voice/tts.py "$KOKORO"
"$PY" voice/mouths.py

echo "2/4 music, effects and mix"
node render/cues.mjs
(cd build && for part in voice fx score mix; do "$PY" "../sound/$part.py"; done)

echo "3/4 pictures: 2,700 frames in nine pieces, two at a time"
seq 0 300 2400 | xargs -P 2 -I{} sh -c \
  'node render/render.mjs "$1" "$(($1 + 300))" 60 "build/film/$(printf %04d "$1").mp4" 15' _ {}

echo "4/4 one file"
for piece in build/film/*.mp4; do echo "file 'film/$(basename "$piece")'"; done > build/film.txt
ffmpeg -y -v error -f concat -safe 0 -i build/film.txt -i build/mix.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 20 -tune animation -x264-params aq-mode=3 -refs 4 -level 4.1 -g 60 -pix_fmt yuv420p \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -color_range tv \
  -c:a aac -b:a 256k -movflags +faststart ../bitcoin-buddy-explainer.mp4
node render/captions.mjs
