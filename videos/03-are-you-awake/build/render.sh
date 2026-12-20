#!/bin/bash
# Render from source on a Mac with the Swift toolchain and ffmpeg.
set -euo pipefail
cd "$(dirname "$0")"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
bash picture.sh "$work"
bash sound.sh "$work"
bash mix.sh "$work"
