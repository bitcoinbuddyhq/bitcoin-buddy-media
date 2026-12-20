# Bitcoin Buddy · Their call

[Watch the 55-second film](renders/bitcoin-buddy-core-mission-v2.mp4) · 1080 × 1080 · 30 fps · stereo

Two friends meet for coffee. Six months later, one messages the other just after midnight. The film rewinds to ask what the other friend could have said before that first purchase.

The characters, the conversation, the dollar amounts and the six-month price drop are fictional. The two accounts of helping 50+ people and about 20 friends come from [VISION.md](../../VISION.md). The playbook cover illustrates the project in progress. The message at 0:10 contains strong language.

## Rebuild

Run these commands from this folder with Python 3, Node.js, npm and FFmpeg available. HyperFrames is pinned in the npm scripts. The first run may download dependencies, browser binaries and fonts.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r build/requirements.txt
npm run build
npm run check
npm run render
```

Use `npm run dev` after the build to preview. The generated `index.html` and `assets/audio/score.wav` are local build outputs.

## Editing

- Edit the copy in [build/film.html](build/film.html). Type a dollar sign twice there to display a single dollar sign in the film.
- [build/scenes.py](build/scenes.py) draws the café, characters, chat portraits and books. [build/film.css](build/film.css) lays out the shots.
- [build/motion.js](build/motion.js) controls the GSAP timeline. [build/audio.py](build/audio.py) synthesizes the piano, percussion, notification and book impacts with NumPy. Both files use absolute seconds from the start of the film.
- Rebuild after changing the template, illustrations or soundtrack. The timeline and stylesheet load directly.

| Time | Scene |
| --- | --- |
| 0:00 | First purchase |
| 0:05 | A hypothetical 70% drop |
| 0:09 | The friend’s message |
| 0:16 | Rewind to the café |
| 0:24 | Our pitch |
| 0:27 | Two bitcoiners’ experiences |
| 0:34 | An example conversation |
| 0:44 | The playbook |
| 0:50 | Invitation to share a story |
