#!/usr/bin/env python3
"""Paul's in-head breaths for scripts/breath.luau (research/10 C20).

Cut from the same real CC0 recordings the voice pipeline uses (Joseph SARDIN, BigSoundBank:
2195 a man breathing, 1103 a breathless man, 1404/1405 sighs), so his breath between lines and
his breath in a line are the same body. Each file is a different cut with a slightly different
rate, so the scheduler never plays the same breath twice in a row.

    python3 tools/make_paul_breaths.py            # breaths
    python3 tools/make_paul_breaths.py --heart    # heartbeats
"""
import os, sys
import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "voice"))
import humanize as H  # noqa: E402

SR = 48000
OUT = os.path.join(ROOT, "game", "assets", "audio", "sfx", "paul")


def main():
    os.makedirs(OUT, exist_ok=True)
    plan = {"breath_in": ("breath", 4), "breath_shaky": ("shaky", 4), "breath_out": ("exhale", 3)}
    for name, (kind, n) in plan.items():
        cuts = H.BREATH_CUTS["male"][kind]
        for i in range(n):
            sid, a, b = cuts[i % len(cuts)]
            x = H._decode(sid, SR)[int(a * SR): int(b * SR)].copy()
            x = H.resample(x, 1.0 + 0.03 * (i - n / 2) / n) if i else x
            from scipy import signal
            b2, a2 = signal.butter(2, 110 / (SR / 2), "high")
            x = signal.lfilter(b2, a2, x).astype(np.float32)
            x = H.fade(x, SR, 25, 140)
            x = x * (0.5 / (np.max(np.abs(x)) + 1e-9))   # peak -6 dBFS; the game sets the level
            path = os.path.join(OUT, f"{name}_{i + 1}.wav")
            sf.write(path, x, SR, subtype="PCM_16")
            print(path, f"{len(x) / SR:.2f} s")


if __name__ == "__main__" and "--heart" not in sys.argv:
    main()


def heartbeats():
    """Paul's heartbeat as heard from inside (AUDIO_DESIGN §2.2, PRODUCTION_BIBLE §6.2): body
    conduction, so almost no air in it. Each beat is S1 ("lub", mitral and tricuspid closing,
    about 30-60 Hz, 100 ms) then S2 ("dub", aortic and pulmonary, a little higher and shorter)
    about 0.3 s later, low-passed at 180 Hz. Three takes with different spacing and weight."""
    from scipy import signal
    rng = np.random.default_rng(1418)
    for i, (gap, w2) in enumerate(((0.30, 0.65), (0.28, 0.55), (0.32, 0.72))):
        n = int(SR * 0.75)
        t = np.arange(n) / SR
        x = np.zeros(n, np.float32)
        for at, f0, dur, w in ((0.02, 44, 0.11, 1.0), (0.02 + gap, 58, 0.08, w2)):
            m = (t >= at) & (t < at + dur * 3)
            tt = t[m] - at
            env = (1 - np.exp(-tt / 0.006)) * np.exp(-tt / dur)
            f = f0 * (1 + 0.25 * np.exp(-tt / 0.02))        # a small downward chirp, like a valve
            x[m] += (w * env * np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32)
        x += (rng.normal(0, 1, n) * 0.004).astype(np.float32) * (np.abs(x) > 0.01)
        b, a = signal.butter(4, 180 / (SR / 2), "low")
        x = signal.lfilter(b, a, x).astype(np.float32)
        x = H.fade(x, SR, 2, 60)
        x = x * (0.6 / (np.max(np.abs(x)) + 1e-9))
        path = os.path.join(OUT, f"heart_{i + 1}.wav")
        sf.write(path, x, SR, subtype="PCM_16")
        print(path)


if __name__ == "__main__" and "--heart" in sys.argv:
    heartbeats()
