#!/usr/bin/env python3
"""Mary's mouth tracks: lip sync baked from her own recordings (R16-6).

    python3 tools/make_mary_mouth.py

Shipped games bake dialogue mouth motion offline from the audio (Valve's phoneme extractor in the
Source SDK, the FaceFX analysis most AAA studios use), because a line that is played the same way
every time should move the face the same way every time, in sync with the sound and at no runtime
cost. Mary has one phrase, "Who's that?", so the analysis is small and exact:

- jaw: the loudness envelope (RMS over 20 ms windows, attack 25 ms, release 90 ms, normalised to
  the line's 95th percentile and shaped by a square root, so quiet syllables still part the lips);
- pucker: "Who's" is a rounded vowel ([u]); "that" an open one ([ae]). The syllables are the
  envelope's bursts (above 18 % for at least 60 ms, split at dips below 40 % of the burst's peak),
  and they alternate who/that from the first one. The pucker leads the sound by 60 ms (the lips
  round before the voice starts, as coarticulation does) and the jaw on a "who" is held down to
  half, so the two read as different words.

Writes game/assets/scripts/data/mary_mouth.luau: per line id, 30 frames a second of jaw and
pucker as integers 0-100. Re-run after replacing a recording of Mary.
"""
from __future__ import annotations

import json
import os
import wave

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VO = os.path.join(ROOT, "game", "assets", "audio", "vo")
OUT = os.path.join(ROOT, "game", "assets", "scripts", "data", "mary_mouth.luau")
LINES = {  # line id (data/dialogue.luau) -> (clip, syllables in the script)
    "mary_recognition": ("mary_recognition.wav", 2),   # Who's that?
    "mary_pain": ("mary_pain.wav", 6),                 # Who's that. x3
    "mary_fear": ("mary_fear.wav", 2),
    "mary_question": ("mary_question.wav", 2),
    "mary_palko": ("mary_palko.wav", 2),               # Pal-ko
}
FPS = 30
ROUNDED = {"mary_palko": [1]}   # which syllables are rounded when the line is not "Who's that": the [o] of -ko


def read(path):
    with wave.open(path) as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    dt = {1: np.int8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dt).astype(np.float64).reshape(-1, ch).mean(1)
    return x / float(np.iinfo(dt).max), sr


def envelope(x, sr):
    win = int(0.02 * sr)
    hop = sr // FPS
    frames = max(1, (len(x) - win) // hop + 1)
    rms = np.array([np.sqrt(np.mean(x[i * hop:i * hop + win] ** 2)) for i in range(frames)])
    a, r = 1 - np.exp(-1 / (0.025 * FPS)), 1 - np.exp(-1 / (0.090 * FPS))
    out, y = np.zeros_like(rms), 0.0
    for i, v in enumerate(rms):
        y += (a if v > y else r) * (v - y)
        out[i] = y
    ref = np.percentile(out, 95) or 1.0
    return np.sqrt(np.clip(out / ref, 0, 1))


def syllables(env, want):
    """The bursts, split at their deepest interior dips until there are as many as the script has."""
    spans = bursts(env)
    while len(spans) < want and spans:
        best = None
        for n, (a, b) in enumerate(spans):
            seg = env[a:b]
            m = int(0.12 * FPS)
            if len(seg) < 2 * m + 1:
                continue
            k = m + int(np.argmin(seg[m:len(seg) - m]))
            score = seg.max() - seg[k]   # the deeper the dip below the burst's peak, the likelier a boundary
            if best is None or score > best[0]:
                best = (score, n, a + k)
        if best is None:
            break
        _, n, cut = best
        a, b = spans[n]
        spans[n:n + 1] = [(a, cut), (cut, b)]
    return spans


def bursts(env):
    on = env > 0.18
    spans, i = [], 0
    while i < len(env):
        if on[i]:
            j = i
            while j < len(env) and on[j]:
                j += 1
            if (j - i) / FPS >= 0.06:
                # Split a burst at a deep dip (two syllables run together).
                seg = env[i:j]
                peak = seg.max()
                cut = [k for k in range(2, len(seg) - 2)
                       if seg[k] < 0.4 * peak and seg[k] <= seg[k - 1] and seg[k] <= seg[k + 1]]
                start = i
                for k in cut:
                    spans.append((start, i + k))
                    start = i + k
                spans.append((start, j))
            i = j
        else:
            i += 1
    return spans


def track(line_id, path, want):
    x, sr = read(path)
    env = envelope(x, sr)
    spans = syllables(env, want)
    jaw, pucker = env.copy(), np.zeros_like(env)
    lead = int(round(0.06 * FPS))
    rounded = ROUNDED.get(line_id, None)
    for n, (a, b) in enumerate(spans):
        is_who = (n % 2 == 0) if rounded is None else (n in rounded)
        if is_who:
            jaw[a:b] *= 0.5
            lo, hi = max(0, a - lead), b
            ramp = np.minimum(1, np.minimum(np.arange(hi - lo) + 1, hi - np.arange(lo, hi)) / 3)
            pucker[lo:hi] = np.maximum(pucker[lo:hi], ramp)
    q = lambda v: [int(round(100 * float(np.clip(t, 0, 1)))) for t in v]  # noqa: E731
    return {"jaw": q(jaw), "pucker": q(pucker), "syllables": len(spans), "seconds": len(x) / sr}


def main():
    tracks = {}
    for line_id, (clip, want) in LINES.items():
        p = os.path.join(VO, clip)
        if os.path.exists(p):
            tracks[line_id] = track(line_id, p, want)
            print(line_id, f"{tracks[line_id]['seconds']:.2f} s", tracks[line_id]["syllables"], "syllables")
    with open(OUT, "w") as fh:
        fh.write("--!strict\n-- GENERATED by tools/make_mary_mouth.py from Mary's recordings; do not edit.\n")
        fh.write("-- Per line: 30 frames a second of jaw and pucker, 0-100 (mary_face.luau reads them).\n")
        fh.write("local M = {}\nM.FPS = %d\n" % FPS)
        for line_id, t in tracks.items():
            fh.write('M[%s] = { jaw = { %s }, pucker = { %s } }\n'
                     % (json.dumps(line_id), ", ".join(map(str, t["jaw"])), ", ".join(map(str, t["pucker"]))))
        fh.write("return M\n")
    print("wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
