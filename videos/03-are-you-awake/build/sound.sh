#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
work="${1:?output directory required}"
swiftc -O -module-cache-path "$work/swift-cache" Score.swift -o "$work/music"
"$work/music" | ffmpeg -loglevel error -y -f f32le -ar 48000 -ac 2 -i - -c:a pcm_s24le "$work/music.wav"
