"""How loud each character's line is, a hundred times a second: the film opens their mouths with it."""

import json, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VO = json.loads((ROOT / "film" / "vo.json").read_text())
out = {}
for line in json.loads((ROOT / "voice" / "lines.json").read_text()):
    if line["who"] == "n":
        continue
    w = wave.open(str(ROOT / "build" / "voice" / f"{line['file']}.wav"))
    a = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    a = a[int(VO[line["id"]]["words"][0]["s"] * 24000) :]
    n = 240
    r = np.sqrt(np.mean(a[: len(a) // n * n].reshape(-1, n) ** 2, 1))
    r = np.convolve(r, np.hanning(7) / np.hanning(7).sum(), "same")
    out[line["id"]] = [round(float(x), 3) for x in np.clip(r / np.percentile(r, 95), 0, 1)]
(ROOT / "film" / "env.json").write_text(json.dumps(out) + "\n")
