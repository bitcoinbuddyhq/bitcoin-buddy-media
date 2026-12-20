#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
work="${1:?output directory required}"
mkdir -p "$work"
swiftc -O -module-cache-path "$work/swift-cache" Night.swift -o "$work/film"
"$work/film" | ffmpeg -loglevel error -y -f rawvideo -framerate 30 -pix_fmt rgba -s 1080x1080 -i - -vf 'scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p' -c:v libx264 -crf 16 -preset fast -colorspace bt709 -color_trc bt709 -color_primaries bt709 -an "$work/picture.mp4"
