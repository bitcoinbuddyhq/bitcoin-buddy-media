#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
work="${1:?input directory required}"
mkdir -p ../renders
ffmpeg -loglevel error -y -i "$work/picture.mp4" -i "$work/music.wav" -map 0:v:0 -map 1:a:0 -c:v copy -af volume=2dB -c:a aac -b:a 192k -movflags +faststart -metadata title="Are you awake? | Bitcoin Buddy" -metadata comment="Concept film. Fictional conversations and recreated interface. Time compressed." "../renders/are-you-awake.mp4"
