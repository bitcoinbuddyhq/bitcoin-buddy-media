# Core mission video

Watch it: [bitcoin-buddy-core-mission.mp4](renders/bitcoin-buddy-core-mission.mp4) (85 seconds, 1080x1080 square).

Made with [HyperFrames](https://hyperframes.heygen.com). Two generator scripts produce all assets and compositions:

- `python3 build/audio.py` synthesizes the music beds (`assets/audio/`) and sound effects (`assets/sfx/`) using Python's standard library.
- `python3 build/scenes.py` writes `index.html` and every scene file in `compositions/`. Edit the generator, not its output.

To rebuild and render:

```bash
npm run build
npm run check
npm run render
```
