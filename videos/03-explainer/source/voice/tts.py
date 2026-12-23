"""Speaks lines.json with Kokoro-82M and writes down when each word starts and ends.

python tts.py <folder with model.onnx, tokenizer.json and voices/>
"""

import json, re, sys, wave
from pathlib import Path
import numpy as np, onnxruntime as ort, espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from phonemizer.backend import EspeakBackend

EspeakWrapper.set_library(espeakng_loader.get_library_path())
EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
HERE = Path(__file__).resolve().parent
DL = Path(sys.argv[1])
OUT = HERE.parent / "build" / "voice"
LINES = json.loads((HERE / "lines.json").read_text())
vocab = json.loads((DL / "tokenizer.json").read_text())["model"]["vocab"]
so = ort.SessionOptions()
so.intra_op_num_threads = 4
sess = ort.InferenceSession(str(DL / "model.onnx"), so, providers=["CPUExecutionProvider"])
E2M = sorted(
    {
        "ʔˌn\u0329": "tᵊn",
        "ʔn\u0329": "tᵊn",
        "ʔn": "tᵊn",
        "ʔ": "t",
        "a^ɪ": "I",
        "a^ʊ": "W",
        "d^ʒ": "ʤ",
        "e^ɪ": "A",
        "e": "A",
        "t^ʃ": "ʧ",
        "ɔ^ɪ": "Y",
        "ə^l": "ᵊl",
        "ʲo": "jo",
        "ʲə": "jə",
        "ʲ": "",
        "ɚ": "əɹ",
        "r": "ɹ",
        "x": "k",
        "ç": "k",
        "ɐ": "ə",
        "ɬ": "l",
        "\u0303": "",
    }.items(),
    key=lambda kv: -len(kv[0]),
)
back = {}


def g2p(word, brit):
    k = "en-gb" if brit else "en-us"
    if k not in back:
        back[k] = EspeakBackend(k, preserve_punctuation=True, with_stress=True, tie="^")
    ps = back[k].phonemize([word])[0].strip()
    for a, b in E2M:
        ps = ps.replace(a, b)
    ps = re.sub(r"(\S)\u0329", r"ᵊ\1", ps).replace("\u0329", "")
    if brit:
        ps = ps.replace("e^ə", "ɛː").replace("iə", "ɪə").replace("ə^ʊ", "Q")
    else:
        ps = ps.replace("o^ʊ", "O").replace("ɜːɹ", "ɜɹ").replace("ɜː", "ɜɹ").replace("ɪə", "iə").replace("ː", "")
    ps = ps.replace("ɹɹ", "ɹ")
    return ps.replace("^", "").replace("o", "ɔ") if not brit else ps.replace("^", "")


def voice(spec):
    tot = 0
    for part in spec.split("+"):
        n, w = (part.split("*") + ["1"])[:2]
        tot = tot + float(w) * np.fromfile(DL / "voices" / f"{n}.bin", np.float32).reshape(-1, 1, 256)
    return tot


PUNCT = ".,!?;:…—"


def synth(line):
    brit = line["voice"].startswith("b")
    # Phonemize the whole phrase for natural reductions, then keep a word map through the spaces.
    words = line["text"].split()
    fix = line.get("say", {})
    ids, owner = [], []
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if w[-1] in PUNCT or w[-1] == '"':
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    first = True
    for ch in chunks:
        bare = [re.sub(r"[^\w\'’%-]", "", words[i]) for i in ch]
        ps = g2p(" ".join(bare), brit).split(" ")
        if len(ps) != len(bare):
            ps = [g2p(b, brit).replace(" ", "") for b in bare]
        for j, i in enumerate(ch):
            p = fix.get(re.sub(r"[^\w\'’%-]", "", words[i]).lower(), ps[j])
            tail = re.search(r"[.,!?;:…—]+$", words[i])
            p += tail.group(0) if tail else ""
            if not first:
                ids.append(vocab[" "])
                owner.append(-1)
            first = False
            for c in p:
                if c in vocab:
                    ids.append(vocab[c])
                    owner.append(i)
                else:
                    print("  no token for", repr(c), "in", words[i], p)
            line.setdefault("ph", []).append(p)
    v = voice(line["voice"])
    st = v[min(len(ids), 509)]
    out = sess.run(
        None,
        {
            "input_ids": np.array([[0] + ids + [0]], np.int64),
            "style": st.astype(np.float32),
            "speed": np.array([line.get("speed", 1.0)], np.float32),
        },
    )
    wav, dur = out[0].reshape(-1), out[1].reshape(-1)
    t = np.concatenate([[0], np.cumsum(dur)]) * 600 / 24000
    spans = {}
    for k, o in enumerate(owner):
        if o < 0:
            continue
        a, b = t[k + 1], t[k + 2]
        s = spans.setdefault(o, [a, b])
        s[1] = b
    return wav, [
        {"w": words[i], "s": round(float(spans[i][0]), 3), "e": round(float(spans[i][1]), 3)} for i in range(len(words))
    ]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for line in LINES:
        wav, words = synth(line)
        a = np.clip(wav, -1, 1)
        pcm = (a * 32767).astype("<i2")
        with wave.open(str(OUT / f"{line['file']}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(pcm.tobytes())
        meta[line["id"]] = {"dur": round(len(wav) / 24000, 3), "words": words, "who": line["who"]}
        print(f"{line['id']:10} {len(wav) / 24000:5.2f}s  {' '.join(line['ph'])}")
    (HERE.parent / "film" / "vo.json").write_text(json.dumps(meta, indent=1) + "\n")
