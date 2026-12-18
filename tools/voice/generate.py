"""Render every line in game/data/dialogue.json to WAV with Kokoro + the humaniser.

Usage:
  python tools/voice/generate.py --model kokoro-v1.0.onnx --voices voices-v1.0.bin \
      [--only paul_its_me,mary_pain] [--out game/assets/audio/vo]

Output files: <line_id>.wav, or <line_id>__<variant>.wav for Paul's Nerve variants.
A manifest (manifest.json) lists every file with speaker, variant, duration and text.
"""
import argparse
import json
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import humanize as H  # noqa: E402
from markup import parse  # noqa: E402
from profiles import INTONATION, NERVE, PROFILES  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


class Voice:
    def __init__(self, model, voices):
        from kokoro_onnx import Kokoro
        self.k = Kokoro(model, voices)
        self.sr = 24000
        self._styles = {}

    def style(self, mix):
        key = tuple(mix)
        if key not in self._styles:
            total = sum(w for _, w in mix)
            self._styles[key] = sum(self.k.get_voice_style(v) * (w / total) for v, w in mix).astype(np.float32)
        return self._styles[key]

    def say(self, text, mix, speed):
        audio, sr = self.k.create(text, voice=self.style(mix), speed=float(speed), lang="en-us")
        self.sr = sr
        return np.asarray(audio, np.float32)


def contour(x, sr, kind):
    """Shape the pitch over the phrase (applied as varispeed so it stays natural)."""
    n = len(x)
    t = np.linspace(0, 1, n)
    if kind == "rise":
        rate = 1.0 + 0.06 * np.clip((t - 0.5) / 0.5, 0, 1) ** 1.5
    elif kind == "rise_late":
        rate = 1.0 + 0.09 * np.clip((t - 0.7) / 0.3, 0, 1) ** 2
    else:
        rate = np.ones(n)
    rate = rate / rate.mean()
    return H.varispeed(x, rate)


def render_speech(v, text, prof, mods, whisper, cut):
    pitch = prof["pitch"] * mods.get("pitch", 1.0)
    speed = prof["speed"] * mods.get("speed", 1.0)
    raw = v.say(text, prof["voices"], speed)
    sr = v.sr
    # Pitch, vocal-tract length, melody range, tremor, contour and pitch scatter through Praat's
    # PSOLA, so an 87-year-old is an old voice and a five-year-old a small one, not a sped-up
    # tape. (Before December 2026 this was varispeed, which moved the formants with the pitch.)
    trh = mods.get("tremor_hz") or prof["tremor_hz"]
    trs = prof.get("tremor_st", 0.0) + mods.get("tremor_st", 0.0)
    x = H.praat_shape(raw, sr, pitch=pitch, formant=prof.get("formant", 1.0),
                      range_factor=prof.get("range", 1.0) * mods.get("range", 1.0),
                      tremor_hz=trh, tremor_st=trs, contour=mods.get("contour"),
                      jitter_st=prof.get("jitter_st", 0.0) * mods.get("jitter", 1.0))
    # Cycle-level instability that PSOLA cannot add: a little varispeed jitter, and shimmer.
    x = H.jitter_tremor(x, sr, prof["jitter"] * 0.4 * mods.get("jitter", 1.0))
    x = H.shimmer_am(x, sr, prof["shimmer"] * mods.get("shimmer", 1.0), trh, prof["tremor_depth"] + mods.get("tremor_depth", 0.0))
    air = mods.get("breathiness", prof["breathiness"]) + mods.get("breath", 0.0)
    w = max(prof.get("whisper", 0.0), mods.get("whisper", 0.0), 0.95 if whisper else 0.0)
    if w > 0:
        x = H.whisper(x, sr, keep_voice=1.0 - w)
    elif air > 0:
        x = H.breathiness(x, sr, air)
    if prof.get("roughness_depth"):
        x = H.roughness(x, sr, prof["roughness_hz"], prof["roughness_depth"])
    if prof.get("subharmonic"):
        x = H.subharmonic(x, sr, prof["subharmonic"])
    if cut:
        x = H.cut_off(x, sr, keep=0.6)
    return H.fade(x, sr)


def render_line(v, line, variant=None):
    prof = PROFILES[line.get("voice") or line["speaker"]]
    mods = {}
    if variant:
        mods.update(NERVE[variant])
    if line.get("intonation"):
        mods.update(INTONATION[line["intonation"]])
    text = line["variants"][variant] if variant else line["text"]
    sr = v.sr
    parts = [H.silence(sr, 120)]
    for seg in parse(text):
        if seg[0] == "speech":
            parts.append(render_speech(v, seg[1], prof, mods, seg[2], seg[3]))
            sr = v.sr
            # Natural micro-gap between phrases.
            parts.append(H.silence(sr, int(H.RNG.uniform(40, 90))))
        elif seg[0] == "breath":
            lvl = prof["breath_level"] * (1.6 if variant == "breaking" else 1.0)
            parts.append(H.real_breath(sr, seg[1], lvl, prof.get("body", "male"), prof.get("breath_rate", 1.0)))
            parts.append(H.silence(sr, 60))
        elif seg[0] == "pause":
            jitter_ms = H.RNG.uniform(-0.12, 0.12) * seg[1]
            parts.append(H.silence(sr, max(0, seg[1] + jitter_ms)))
    # Frightened people breathe audibly when they stop talking.
    if variant in ("shaken", "breaking"):
        parts.append(H.real_breath(sr, "exhale" if variant == "shaken" else "shaky", prof["breath_level"],
                                   prof.get("body", "male"), prof.get("breath_rate", 1.0)))
    parts.append(H.silence(sr, 150))
    x = np.concatenate(parts)
    ch = line.get("filter") or prof["channel"]
    if ch == "phone":
        x = H.phone(x, sr)
    elif ch == "monitor_crosstalk":
        x = H.monitor_crosstalk(x, sr)
    elif ch == "microcassette":
        x = H.microcassette(x, sr)
    elif ch == "close":
        x = H.close_mic(x, sr)
    else:
        x = H.room(x, sr)
    return H.normalize(x, -3.0), sr, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="kokoro-v1.0.onnx")
    ap.add_argument("--voices", default="voices-v1.0.bin")
    ap.add_argument("--dialogue", default=os.path.join(ROOT, "game", "data", "dialogue.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "game", "assets", "audio", "vo"))
    ap.add_argument("--only", default="")
    ap.add_argument("--seed", type=int, default=1998)
    a = ap.parse_args()
    H.seed(a.seed)
    os.makedirs(a.out, exist_ok=True)
    data = json.load(open(a.dialogue))
    only = set(filter(None, a.only.split(",")))
    v = Voice(a.model, a.voices)
    mpath = os.path.join(a.out, "manifest.json")
    old = json.load(open(mpath)) if os.path.exists(mpath) else []
    manifest = []
    for line in data["lines"]:
        if only and line["id"] not in only:
            continue
        variants = list(line["variants"]) if "variants" in line else [None]
        for var in variants:
            x, sr, text = render_line(v, line, var)
            name = f"{line['id']}__{var}.wav" if var else f"{line['id']}.wav"
            sf.write(os.path.join(a.out, name), x, sr, subtype="PCM_16")
            manifest.append({"file": name, "id": line["id"], "speaker": line["speaker"],
                             "variant": var, "seconds": round(len(x) / sr, 2), "text": text})
            print(f"{name:40s} {len(x) / sr:5.2f}s")
    # --only regenerates some lines; keep everyone else's entries, in dialogue order.
    done = {m["file"] for m in manifest}
    order = {l["id"]: i for i, l in enumerate(data["lines"])}
    merged = manifest + [m for m in old if m["file"] not in done and m["id"] in order]
    merged.sort(key=lambda m: (order[m["id"]], m["file"]))
    with open(mpath, "w") as f:
        json.dump(merged, f, indent=1)


if __name__ == "__main__":
    main()
