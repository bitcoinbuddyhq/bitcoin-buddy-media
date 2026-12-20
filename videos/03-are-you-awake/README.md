# Are you awake?

[Watch the 48-second cut](renders/are-you-awake.mp4) · 1080 × 1080 · 30 fps · stereo

Mum texts at 2:13 a.m. after a bitcoin crash. Eleven more notifications follow. This alternative launch video shows how the bitcoin friend can write one message and reach everyone in separate Signal chats.

Mum remembers the risk they discussed before she bought bitcoin. The conversations and the news scenario are fictional. The Signal screens recreate the bot’s Friends → Announce flow and compress the time between sends.

## Rebuild

On macOS with Swift and FFmpeg (including libx264), run the following from this folder.

```sh
bash build/render.sh
```

[Picture and timing](build/Night.swift) and [original music and sound effects](build/Score.swift) are generated locally. The script writes [the MP4](renders/are-you-awake.mp4). No external media files are needed.
