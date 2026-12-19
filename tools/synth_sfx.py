#!/usr/bin/env python3
"""Synthesised placeholder sound effects that have no recording yet (48 kHz mono, 16-bit).

    python3 tools/synth_sfx.py

paralysis_onset.wav: AUDIO_DESIGN.md ST08. Room tone low-passed from 20 kHz down to 300 Hz
over 2 s (the world going away), then tinnitus at 6.3 kHz that swells and holds, under a slow
pulse at 52 bpm (his heart, heard from inside). 8 s; the sequence fades it with the volume.
cloth_take.wav, cloth_drop.wav: a dish towel lifted, and set or fallen down (towel.luau).
toy_tone_1..4.wav, toy_buzz.wav: the 1978 four-light memory toy on the title screen (toy.luau):
a small speaker driven by a square wave (415, 310, 252 and 209 Hz, the classic toy's tones),
band-limited by the cone, with a soft click on. The buzz is 42 Hz for 1.2 s.
salt_pour.wav: table salt running from a canister spout onto floorboards (salt.luau): a dense
hiss of tiny grain ticks, high-passed, 0.5 s, looped by the script while he pours.
lighter.wav, cig_draw.wav, cig_exhale.wav: the cigarette on the back porch (marlboros.luau): a
Bic's wheel scraping the flint, the spark, and the butane catching; one draw on a cigarette (the
paper and tobacco crackling under a slow breath in); and the long breath out into the cold.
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


def salt_pour(seed=11, seconds=0.5):
    """Grains: thousands of sub-millisecond ticks at random, band-passed 3-9 kHz, even level so
    the script can chain it. Placeholder until the Foley session."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    x = np.zeros(n)
    idx = rng.integers(0, n - 40, int(seconds * 9000))
    for k in range(24):
        x[idx + k] += rng.standard_normal(len(idx)) * np.exp(-k / 5)
    hp = x - one_pole_sweep(x, 3000, 3000, 0.01)
    y = one_pole_sweep(hp, 9000, 9000, 0.01)
    f = int(0.01 * SR)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y / max(1e-9, np.max(np.abs(y))) * 0.5


def _band(x, lo, hi):
    y = x - one_pole_sweep(x, lo, lo, 0.01)
    return one_pole_sweep(y, hi, hi, 0.01)


def lighter(seed=1984):
    """A disposable lighter: the steel wheel dragged over the flint (a 70 ms burst of rough
    scrape), a bright spark tick, then the gas: a soft band-limited rush that settles into a
    low flutter for half a second and stops when his thumb comes off."""
    rng = np.random.default_rng(seed)
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    m = int(0.07 * SR)
    scrape = rng.standard_normal(m) * (1 + 0.8 * np.sign(np.sin(2 * np.pi * 140 * t[:m])))
    x[int(0.02 * SR):int(0.02 * SR) + m] += _band(scrape, 1500, 7000) * np.hanning(m) * 1.2
    i = int(0.095 * SR)
    k = np.arange(int(0.004 * SR))
    x[i:i + len(k)] += rng.standard_normal(len(k)) * np.exp(-k / (0.0006 * SR)) * 2.2
    gas = rng.standard_normal(n)
    gas = _band(gas, 250, 2400) * (1 + 0.25 * np.sin(2 * np.pi * 11 * t))
    env = np.clip((t - 0.1) / 0.05, 0, 1) * np.clip((0.95 - t) / 0.08, 0, 1)
    x += gas * env * 0.35
    return x / max(1e-9, np.max(np.abs(x))) * 0.55


def cig_draw(seed=77, seconds=1.8):
    """A draw: air pulled through the filter (a narrow breathy hiss that swells and falls) and
    the ember eating paper, a sparse crackle of tiny pops that thickens at the top of the breath."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    shape = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 1.5
    air = _band(rng.standard_normal(n), 900, 4200) * shape * 0.18
    pops = np.zeros(n)
    for c in rng.choice(n - 200, int(70 * seconds), replace=False):
        if rng.random() < shape[c] * 0.9:
            k = np.arange(int(rng.integers(30, 120)))
            pops[c:c + len(k)] += rng.standard_normal(len(k)) * np.exp(-k / 12) * rng.uniform(0.3, 1)
    pops = _band(pops, 2500, 11000)
    x = air + pops * 0.6
    return x / max(1e-9, np.max(np.abs(x))) * 0.4


def cig_exhale(seed=31, seconds=2.6):
    """The breath out, long and through pursed lips: low, wide, no voice."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.25, 0, 1) * np.clip((seconds - t) / 1.4, 0, 1) ** 1.3
    x = _band(rng.standard_normal(n), 300, 2200) * env
    return x / max(1e-9, np.max(np.abs(x))) * 0.3


def cigarette_sounds():
    write("lighter.wav", lighter())
    write("cig_draw.wav", cig_draw())
    write("cig_exhale.wav", cig_exhale())


def toy_tone(hz, seconds=0.5):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * hz * t))
    # A two-inch speaker in a plastic case: no deep bass, rolled-off highs, a little cabinet buzz.
    y = one_pole_sweep(sq, 3200, 3200, 0.01)
    y = y - one_pole_sweep(y, 180, 180, 0.01)
    env = np.minimum(1, t / 0.004) * np.clip((seconds - t) / 0.06, 0, 1)
    return y * env * 0.32


def toy_buzz():
    return toy_tone(42, 1.2) * 1.4


def toy_sounds():
    for i, hz in enumerate((415, 310, 252, 209), 1):
        write("toy_tone_%d.wav" % i, toy_tone(hz))
    write("toy_buzz.wav", toy_buzz())


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["salt"]:
        write("salt_pour.wav", salt_pour())
        sys.exit(0)
    if sys.argv[1:] == ["cigarette"]:
        cigarette_sounds()
        sys.exit(0)
    if sys.argv[1:] == ["toy"]:
        toy_sounds()
        sys.exit(0)
    toy_sounds()
    cigarette_sounds()
    write("paralysis_onset.wav", paralysis_onset())
    write("cloth_take.wav", cloth(5, 0.6, 3500, False))
    write("cloth_drop.wav", cloth(6, 0.6, 2500, True))
    write("salt_pour.wav", salt_pour())
