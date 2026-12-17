#!/usr/bin/env python3
"""Synthesised placeholder sound effects that have no recording yet (48 kHz mono, 16-bit).

    python3 tools/synth_sfx.py

paralysis_onset.wav: AUDIO_DESIGN.md ST08. Room tone low-passed from 20 kHz down to 300 Hz
over 2 s (the world going away), then tinnitus at 6.3 kHz that swells and holds, under a slow
pulse at 52 bpm (his heart, heard from inside). 8 s; the sequence fades it with the volume.
cloth_take.wav, cloth_drop.wav: a dish towel lifted, and set or fallen down (towel.luau).
"""
import os, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000


def write(name, x):
    x = np.clip(x, -1, 1)
    path = os.path.join(ROOT, "game", "assets", "audio", "sfx", name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print("wrote", path)


def one_pole_sweep(x, f_from, f_to, seconds):
    """One-pole low-pass whose cutoff falls exponentially from f_from to f_to over `seconds`."""
    y = np.empty_like(x)
    acc = 0.0
    n_sweep = int(seconds * SR)
    for i, v in enumerate(x):
        t = min(i, n_sweep) / n_sweep
        f = f_from * (f_to / f_from) ** t
        a = 1 - np.exp(-2 * np.pi * f / SR)
        acc += a * (v - acc)
        y[i] = acc
    return y


def paralysis_onset():
    rng = np.random.default_rng(1418)
    n = 8 * SR
    t = np.arange(n) / SR
    tone = rng.standard_normal(n) * 0.25                   # room tone (brown-ish after filtering)
    tone = one_pole_sweep(tone, 20000, 300, 2.0)
    tone *= np.minimum(1, t / 0.05) * (0.9 - 0.4 * np.minimum(1, t / 8))
    tin_env = np.clip((t - 1.0) / 2.5, 0, 1) ** 2 * 0.06    # tinnitus swells in after a second
    tin = np.sin(2 * np.pi * 6300 * t + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * tin_env
    beat = np.zeros(n)
    period = 60 / 52
    for k in range(int(8 / period) + 1):
        for off, amp in ((0.0, 1.0), (0.16, 0.6)):          # lub-dub
            i0 = int((k * period + off + 0.5) * SR)
            m = int(0.09 * SR)
            if i0 + m < n:
                tt = np.arange(m) / SR
                beat[i0:i0 + m] += amp * np.sin(2 * np.pi * 48 * tt) * np.exp(-tt / 0.025)
    beat *= 0.35 * np.clip(t / 2.0, 0, 1)
    out = tone + tin + beat
    out[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return out / max(1e-9, np.max(np.abs(out))) * 0.8


def cloth(seed, seconds, peak_hz, thump):
    """Cotton moving: band-limited noise in two or three soft rustles, with an optional low
    thump of it landing (cloth_drop). Placeholders until the Foley session (AUDIO_DESIGN.md)."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    hp = x - one_pole_sweep(x, 400, 400, 0.01)            # remove the low end
    band = one_pole_sweep(hp, peak_hz, peak_hz * 0.6, seconds)
    env = np.zeros(n)
    for c, w, a in ((0.08, 0.06, 1.0), (0.22, 0.09, 0.7), (0.40, 0.07, 0.4)):
        env += a * np.exp(-((t - c) / w) ** 2)
    out = band * env
    if thump:
        i0 = int(0.38 * SR)
        m = int(0.12 * SR)
        tt = np.arange(m) / SR
        out[i0:i0 + m] += 0.5 * np.sin(2 * np.pi * 70 * tt) * np.exp(-tt / 0.03)
    out[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
    return out / max(1e-9, np.max(np.abs(out))) * 0.6


if __name__ == "__main__":
    write("paralysis_onset.wav", paralysis_onset())
    write("cloth_take.wav", cloth(5, 0.6, 3500, False))
    write("cloth_drop.wav", cloth(6, 0.6, 2500, True))
