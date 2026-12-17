"""Signal processing that makes clean TTS sound like a frightened, tired, real person.

Everything here is plain numpy/scipy so it runs anywhere. All functions take and
return float32 mono arrays at sample rate `sr`.

What each effect models:
  jitter      cycle-to-cycle pitch irregularity (healthy voices ~0.5-1%; more in age and fear)
  shimmer     cycle-to-cycle loudness irregularity
  tremor      a slow 4-7 Hz wobble in pitch and loudness (age-related vocal tremor, or fear)
  breathiness turbulent air noise riding on the voice, shaped like the voice's own spectrum
  whisper     the voice with its pitch removed: LPC envelope driven by noise instead of the vocal folds
  breaths     synthesised inhales, shaky inhales and exhales between phrases
"""
import numpy as np
from scipy import signal
from scipy.linalg import solve_toeplitz

RNG = np.random.default_rng(1998)


def seed(n):
    global RNG
    RNG = np.random.default_rng(n)


# ---------------------------------------------------------------- helpers

def smooth_noise(n, sr, cutoff_hz, rng=None):
    """Low-passed Gaussian noise, normalised to unit standard deviation."""
    rng = rng or RNG
    x = rng.standard_normal(n + sr // 2)
    b, a = signal.butter(2, min(cutoff_hz / (sr / 2), 0.99))
    y = signal.filtfilt(b, a, x)[sr // 4: sr // 4 + n]
    return (y / (np.std(y) + 1e-9)).astype(np.float32)


def varispeed(x, rate):
    """Read through x at a per-sample rate (1.0 = normal). Changes pitch and timing together."""
    pos = np.cumsum(rate) - rate[0]
    pos = pos[pos < len(x) - 1]
    return np.interp(pos, np.arange(len(x)), x).astype(np.float32)


def resample(x, factor):
    """Play x `factor` times faster (pitch up by factor, shorter by factor)."""
    n = int(len(x) / factor)
    return signal.resample_poly(x, 1000, int(round(1000 * factor)))[:n].astype(np.float32) if n else x


def envelope(x, sr, ms=12):
    k = max(1, int(sr * ms / 1000))
    return np.sqrt(np.convolve(x * x, np.ones(k) / k, mode="same")).astype(np.float32)


def fade(x, sr, in_ms=4, out_ms=8):
    x = x.copy()
    a, b = int(sr * in_ms / 1000), int(sr * out_ms / 1000)
    if a and len(x) > a:
        x[:a] *= np.linspace(0, 1, a)
    if b and len(x) > b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def silence(sr, ms):
    return np.zeros(int(sr * ms / 1000), np.float32)


# ---------------------------------------------------------------- voice-quality effects

def jitter_tremor(x, sr, jitter=0.006, tremor_hz=0.0, tremor_depth=0.0):
    """Pitch micro-instability plus optional slow tremor, via varispeed with mean rate 1."""
    n = len(x)
    rate = 1.0 + jitter * smooth_noise(n, sr, 40.0)
    if tremor_depth > 0:
        t = np.arange(n) / sr
        # Real tremor is not a perfect sine: let its rate drift a little.
        drift = 1.0 + 0.08 * smooth_noise(n, sr, 0.7)
        phase = 2 * np.pi * np.cumsum(tremor_hz * drift) / sr
        rate += tremor_depth * np.sin(phase)
    return varispeed(x, rate.astype(np.float64))


def shimmer_am(x, sr, shimmer=0.08, tremor_hz=0.0, tremor_depth=0.0):
    n = len(x)
    g = 1.0 + shimmer * smooth_noise(n, sr, 30.0)
    if tremor_depth > 0:
        t = np.arange(n) / sr
        g *= 1.0 + tremor_depth * 6.0 * np.sin(2 * np.pi * tremor_hz * t + 1.1)
    return (x * np.clip(g, 0.2, 2.0)).astype(np.float32)


def lpc(frame, order):
    r = np.correlate(frame, frame, "full")[len(frame) - 1: len(frame) + order]
    if r[0] <= 1e-9:
        return np.r_[1.0, np.zeros(order)]
    r[0] *= 1.0001
    a = solve_toeplitz(r[:-1], -r[1:])
    return np.r_[1.0, a]


def whisper(x, sr, order=18, frame_ms=25, keep_voice=0.0):
    """Replace the vocal-fold source with noise, keeping the vocal tract (LPC envelope).

    keep_voice mixes some of the original back (0 = full whisper, 0.3 = breathy half-voice).
    """
    n = int(sr * frame_ms / 1000)
    hop = n // 2
    win = np.hanning(n).astype(np.float32)
    pre = signal.lfilter([1, -0.95], 1, x).astype(np.float32)
    out = np.zeros(len(x) + n, np.float32)
    noise = RNG.standard_normal(len(x) + n).astype(np.float32)
    for i in range(0, len(x) - n, hop):
        fr = pre[i:i + n] * win
        a = lpc(fr.astype(np.float64), order)
        resid = signal.lfilter(a, 1, fr)
        g = np.sqrt(np.mean(resid ** 2) + 1e-12)
        y = signal.lfilter([1], a, noise[i:i + n] * g) * win
        out[i:i + n] += y.astype(np.float32)
    out = signal.lfilter([1], [1, -0.95], out[:len(x)]).astype(np.float32)
    # Whispers lose low end: no fundamental, weak first formant.
    b, a2 = signal.butter(2, 350 / (sr / 2), "high")
    out = signal.lfilter(b, a2, out).astype(np.float32)
    out *= (np.std(x) + 1e-9) / (np.std(out) + 1e-9) * 0.7
    return ((1 - keep_voice) * out + keep_voice * x).astype(np.float32)


def breathiness(x, sr, amount=0.15):
    """Add aspiration noise that follows the voice's own spectrum and loudness."""
    if amount <= 0:
        return x
    w = whisper(x, sr, keep_voice=0.0)
    return (x + amount * w).astype(np.float32)


def roughness(x, sr, hz=70.0, depth=0.35):
    """Amplitude modulation in the 30-150 Hz range: the 'rough', alarming quality of screams.
    Arnal et al. (2015) found this range is reserved for alarm signals in human vocalisation."""
    t = np.arange(len(x)) / sr
    return (x * (1 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * hz * t)))).astype(np.float32)


def subharmonic(x, sr, level=0.25):
    """Add an octave-down shadow of the voice (pitch halved, same length)."""
    down = varispeed(x, np.full(len(x) * 2, 0.5))
    down = signal.resample_poly(down, 1, 2)[:len(x)]
    down = np.pad(down, (0, max(0, len(x) - len(down))))
    b, a = signal.butter(2, 900 / (sr / 2))
    return (x + level * signal.lfilter(b, a, down)).astype(np.float32)


def cut_off(x, sr, keep=0.65):
    """A word broken off mid-way: keep the first part and stop it with a glottal close."""
    k = max(int(len(x) * keep), int(0.05 * sr))
    y = x[:k].copy()
    m = int(0.012 * sr)
    if len(y) > m:
        y[-m:] *= np.linspace(1, 0, m) ** 2
    return y


# ---------------------------------------------------------------- breaths

def _breath_noise(n, sr, lo, hi, nasal=False):
    x = RNG.standard_normal(n).astype(np.float32)
    b, a = signal.butter(2, [lo / (sr / 2), hi / (sr / 2)], "band")
    y = signal.lfilter(b, a, x)
    # Two broad resonances so it sounds like air in a throat, not a fan.
    for f, q in ((1100 if not nasal else 600, 2.0), (2600, 3.0)):
        bb, aa = signal.iirpeak(f / (sr / 2), q)
        y = y + 0.6 * signal.lfilter(bb, aa, y)
    return (y / (np.max(np.abs(y)) + 1e-9)).astype(np.float32)


def breath(sr, kind="breath", level=0.12, dur=None):
    if kind == "exhale":
        d = dur or RNG.uniform(0.45, 0.7)
        n = int(sr * d)
        env = np.linspace(0, 1, n) ** 0.3 * np.linspace(1, 0, n) ** 1.6
        y = _breath_noise(n, sr, 200, 2500) * env
        return (level * 0.8 * y).astype(np.float32)
    if kind == "shaky":
        d = dur or RNG.uniform(0.7, 1.0)
        n = int(sr * d)
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 0.7
        # A shaky inhale is broken into 3-5 catches by the diaphragm.
        catches = RNG.integers(3, 6)
        gate = 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * np.pi * catches * t + RNG.uniform(0, 6)))
        gate *= 1 + 0.25 * smooth_noise(n, sr, 25)
        y = _breath_noise(n, sr, 400, 5000) * env * np.clip(gate, 0, 1.5)
        return (level * 1.1 * y).astype(np.float32)
    d = dur or RNG.uniform(0.35, 0.55)
    n = int(sr * d)
    t = np.linspace(0, 1, n)
    env = t ** 0.8 * (1 - t) ** 0.4
    y = _breath_noise(n, sr, 500, 5500) * env
    return (level * y).astype(np.float32)


# ---------------------------------------------------------------- channels and rooms

def bandpass(x, sr, lo, hi, order=4):
    sos = signal.butter(order, [lo / (sr / 2), min(hi / (sr / 2), 0.99)], "band", output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def saturate(x, drive=2.0):
    return (np.tanh(drive * x) / np.tanh(drive)).astype(np.float32)


def phone(x, sr):
    """1998 landline: 300-3400 Hz, a little compression and line noise."""
    y = bandpass(x, sr, 300, 3400)
    y = saturate(y / (np.max(np.abs(y)) + 1e-9) * 0.8, 1.8) * 0.6
    y += 0.004 * bandpass(RNG.standard_normal(len(y)).astype(np.float32), sr, 300, 3400)
    return y


def monitor_crosstalk(x, sr):
    """A neighbour's 46-49 MHz cordless call bleeding into an analogue baby monitor:
    narrow band, FM hiss that rises when the signal is weak, short dropouts."""
    y = bandpass(x, sr, 450, 2900)
    y = saturate(y / (np.max(np.abs(y)) + 1e-9) * 0.9, 2.5) * 0.5
    n = len(y)
    strength = np.clip(0.75 + 0.35 * smooth_noise(n, sr, 1.5), 0, 1)
    hiss = bandpass(RNG.standard_normal(n).astype(np.float32), sr, 800, 7000) * 0.06
    out = y * strength + hiss * (1.3 - strength)
    # 2-3 brief dropouts per phrase.
    for _ in range(RNG.integers(1, 4)):
        c = RNG.integers(0, max(1, n - sr // 8))
        L = RNG.integers(sr // 40, sr // 10)
        out[c:c + L] *= 0.1
    return out.astype(np.float32)


def microcassette(x, sr):
    """Answering-machine microcassette: 200-5000 Hz, wow (0.6 Hz) and flutter (7 Hz), hiss."""
    n = len(x)
    t = np.arange(n) / sr
    rate = 1 + 0.004 * np.sin(2 * np.pi * 0.6 * t) + 0.0015 * np.sin(2 * np.pi * 7.1 * t)
    y = varispeed(x, rate)
    y = bandpass(y, sr, 200, 5000)
    y = saturate(y / (np.max(np.abs(y)) + 1e-9) * 0.9, 1.5) * 0.6
    y += 0.01 * bandpass(RNG.standard_normal(len(y)).astype(np.float32), sr, 2000, 9000)
    return y.astype(np.float32)


def room(x, sr, rt60=0.35, wet=0.12, predelay_ms=4):
    """Small furnished room. A synthetic exponential-decay noise IR."""
    n = int(sr * rt60 * 1.2)
    t = np.arange(n) / sr
    ir = RNG.standard_normal(n) * np.exp(-6.9 * t / rt60)
    ir = signal.lfilter(*signal.butter(1, 4000 / (sr / 2)), ir)
    ir = np.r_[np.zeros(int(sr * predelay_ms / 1000)), ir]
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    w = signal.fftconvolve(x, ir)[:len(x)]
    return ((1 - wet) * x + wet * w).astype(np.float32)


def close_mic(x, sr, boost_db=4.0):
    """Proximity effect: something whispering 10 cm from your ear has more low-mid body."""
    b, a = signal.butter(2, 250 / (sr / 2))
    low = signal.lfilter(b, a, x)
    return (x + (10 ** (boost_db / 20) - 1) * low).astype(np.float32)


def normalize(x, peak_db=-3.0):
    p = np.max(np.abs(x)) + 1e-9
    return (x * (10 ** (peak_db / 20) / p)).astype(np.float32)
