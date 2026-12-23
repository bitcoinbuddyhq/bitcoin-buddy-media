# Bitcoin Buddy in 90 seconds

[![The bitcoin friend, a big orange B, is asked by a small black b: "So… should I get some bitcoin?"](poster.jpg)](bitcoin-buddy-explainer.mp4)

An animated explainer: the problem, the Signal bot and the playbook. Its script, pictures and sound were made from scratch for this video.

- [bitcoin-buddy-explainer.mp4](bitcoin-buddy-explainer.mp4): the video. 1920×1080, 30 frames a second, 90 seconds, with sound.
- [bitcoin-buddy-explainer.srt](bitcoin-buddy-explainer.srt): captions. The storyteller's words are already on screen, so this file is for translations and for sites that ask for one.
- [source/](source/): everything needed to make it again.

## What it says

| Time | Words | Picture |
| --- | --- | --- |
| 0:00 | You're the bitcoin friend. And today, somebody finally asks. *"So… should I get some bitcoin?"* | The big orange B and the small b from our logo meet. |
| 0:07 | So you tell them. Everything. Rome. Gold. Austrian economics. A hundred hours of homework, before they've bought a thing. And you lose them. *"Hello?"* | A paper tape of monetary history pours out, books pile up, and the friend walks away. |
| 0:21 | Most people meet bitcoin at a big exchange instead. It asks for their ID, watches every trade, and holds their coins. | A tower with one red eye takes the friend's ID and locks up their coin. |
| 0:30 | But bitcoin is peer-to-peer cash. It should spread from person to person. So we're building two things. | One coin passes to a friend, then across a crowd. The bot and the playbook arrive. |
| 0:37 | First, a bot. Some bitcoiners already sell to friends and family, and juggle it all by hand. With the bot, friends order on Signal. It keeps track of who paid, and who's owed what. It's built to run on your spare Android phone, with no company in the middle. | A seller drops everything they were juggling. A chat, a table of paid and owed, and an old phone marked "Spare" and "In early testing" take over. |
| 0:53 | Second, a playbook. Because no bot can have the conversation for you. It's being written from the best of the orange-pillers. One has helped about 40 friends start. | Asked "What if it crashes?", the bot can only show its menu. Bitcoiners fill the pages of a book marked "Being written". Then the friends of one of them gather, each with a coin. |
| 1:03 | Then came the quantum scare. *"Is bitcoin broken?"* All of them are still holding. And not one friendship got strained. | A front page says "Quantum will break bitcoin!", and a quantum computer comes down over the crowd. The bitcoiner who helped them stays calm, every coin lands back on its friend, and they all squeeze in for a group photo. |
| 1:16 | We're writing down how, so you can do it too. | The photo is a page of the playbook. A pencil is still writing the page next to it. |
| 1:20 | *"So… should I get some bitcoin?"* *"Let's talk."* | The first question again. The bitcoin friend takes a breath, looks at the playbook, and skips the lecture. |
| 1:25 | Bitcoin Buddy. If you're the bitcoin friend, our DMs are open. | The two become the logo. Small print: "The bot is in early testing. The playbook is being written." |

## How it was made

- **Story:** the bitcoiner with about 40 friends is real, and is not named. The newspaper and its headline are made up.
- **Pictures:** the characters are the logo's B and b in 3D, drawn by a small renderer written for this video. No stock art.
- **Voices:** all three are synthetic. They are the voices `af_heart`, `am_puck` and `am_fenrir` of [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0).
- **Music and sound effects:** computed by the scripts in [source/sound/](source/sound/), with no samples. The lecture borrows the opening of Bach's Toccata in D minor, which is in the public domain.
- **Font:** Baloo 2 (SIL Open Font License).

## Make it again

1. Install Node 22 or newer, Python 3, ffmpeg (with x264, rubberband and soxr), chrome-headless-shell and the Baloo 2 font.
2. Install the Python packages: `pip install -r source/voice/requirements.txt`
3. Download the voice model, about 330 MB, from [Kokoro-82M-v1.0-ONNX-timestamped](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX-timestamped). Put `onnx/model.onnx` and `tokenizer.json` in one folder, and `af_heart.bin`, `am_puck.bin` and `am_fenrir.bin` in a `voices` folder inside it.
4. Run the build. It takes 10 to 30 minutes, depending on what else the computer is doing.

```bash
CHROME=/path/to/chrome-headless-shell KOKORO=/path/to/that/folder source/build.sh
```

The pictures use a Mac's graphics (Metal). On another system, change `--use-angle=metal` in [source/render/cdp.mjs](source/render/cdp.mjs).

Where things are in `source/`:

- `film/`: the animation. `timeline.js` is the clock, `cast.js` the characters, `props.js` the objects, `engine.js` the renderer. The scenes, in order, are `s12.js`, `s34.js`, `s5.js`, `s6.js`, `s7.js` and `s8.js`.
- `voice/`: the spoken lines and the script that speaks them.
- `sound/`: instruments, music, effects and the mix.
- `render/`: draws the frames. `sheet.mjs` makes a contact sheet of any moments, which helps while editing: `CHROME=/path/to/chrome-headless-shell node source/render/sheet.mjs sheet.jpg @5,30,60 3 640`
