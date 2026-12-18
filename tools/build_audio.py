#!/usr/bin/env python3
"""Build Mary's ambience, Foley and music clips from real field recordings.

    python3 tools/build_audio.py              # build every clip
    python3 tools/build_audio.py rain_roof    # build only clips whose name contains a word

Every source is a CC0 recording by Joseph SARDIN from BigSoundBank (tools/audio_sources.json).
The raw .ogg files are not kept in the repository. They download once into a cache
(~/.cache/mary_audio, or $MARY_AUDIO_CACHE) and are decoded to 48 kHz mono.

The processing is the kind a sound editor does in a DAW: choosing the take, cutting one
event out of a performance, seamless loop crossfades, the filtering a wall, a window, a
phone line or a 49 MHz baby-monitor speaker puts on a sound, room reverb (convolution with
a decaying-noise impulse), varispeed, and level matching. Nothing here invents a sound from
oscillators, with two exceptions. The North American call-progress tones (dial tone
350+440 Hz and ringback 440+480 Hz, 2 s on and 4 s off) are electronic tones by definition,
and they are generated to the Precise Tone Plan, then sent through a real line-noise
recording. The monitor's feedback squeal and the paralysis tinnitus also stay synthesised,
in tools/synth_sfx.py.

Output: game/assets/audio/{amb,sfx,music}/<name>.wav, 48 kHz mono 16-bit, peak -3 dBFS
unless a recipe says otherwise. The game sets the playback level, so clips are mastered
for headroom, not for loudness.
"""
import json, os, subprocess, sys, urllib.request, wave
import numpy as np
from scipy import signal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "game", "assets", "audio")
SOURCES = json.load(open(os.path.join(ROOT, "tools", "audio_sources.json")))
CACHE = os.environ.get("MARY_AUDIO_CACHE", os.path.expanduser("~/.cache/mary_audio"))
SR = 48000
RNG = np.random.default_rng(1962)          # the year Walter bought the reel-to-reel


# ---------------------------------------------------------------- sources

def src(sid):
    """Decoded mono float64 at 48 kHz for a BigSoundBank id like '1295'."""
    os.makedirs(CACHE, exist_ok=True)
    wav = os.path.join(CACHE, f"{sid}.wav")
    if not os.path.exists(wav):
        ogg = os.path.join(CACHE, f"{sid}.ogg")
        if not os.path.exists(ogg):
            url = f"https://bigsoundbank.com/UPLOAD/ogg/{sid}.ogg"
            print("  downloading", url)
            urllib.request.urlretrieve(url, ogg)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ogg, "-ac", "1", "-ar", str(SR),
                        "-c:a", "pcm_s16le", wav], check=True)
    with wave.open(wav) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
    return x - x.mean()


def cut(sid, a, b=None, pre=0.0):
    x = src(sid)
    i = max(0, int((a - pre) * SR))
    j = len(x) if b is None else min(len(x), int(b * SR))
    return x[i:j].copy()


# ---------------------------------------------------------------- dsp

def sos_filter(x, kind, f, order=2):
    sos = signal.butter(order, f, btype=kind, fs=SR, output="sos")
    return signal.sosfilt(sos, x)

def hp(x, f, o=2): return sos_filter(x, "highpass", f, o)
def lp(x, f, o=2): return sos_filter(x, "lowpass", f, o)
def bp(x, lo, hi, o=2): return sos_filter(x, "bandpass", [lo, hi], o)


def biquad(x, kind, f, gain_db=0.0, q=0.707):
    """RBJ cookbook peaking and shelving EQ."""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w)
    al = s / (2 * q)
    if kind == "peak":
        b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == "low":
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) - (A - 1) * c + sq), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sq)]
        a = [(A + 1) + (A - 1) * c + sq, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sq]
    else:  # high shelf
        sq = 2 * np.sqrt(A) * al
        b = [A * ((A + 1) + (A - 1) * c + sq), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sq)]
        a = [(A + 1) - (A - 1) * c + sq, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sq]
    return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x)


def speed(x, ratio):
    """Varispeed (tape-style): ratio < 1 is slower and lower."""
    from fractions import Fraction
    fr = Fraction(ratio).limit_denominator(200)
    return signal.resample_poly(x, fr.denominator, fr.numerator)


def fade(x, fin=0.005, fout=0.02):
    x = x.copy(); n = len(x)
    a = min(n // 2, int(fin * SR)); b = min(n // 2, int(fout * SR))
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: x[n - b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def db(v): return 10 ** (v / 20)
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-20)


def norm(x, peak=-3.0):
    return x * (db(peak) / (np.abs(x).max() + 1e-12))


def norm_rms(x, target=-20.0, ceiling=-3.0):
    y = x * (db(target) / rms(x))
    pk = np.abs(y).max()
    return y * (db(ceiling) / pk) if pk > db(ceiling) else y


def ir(seconds, brightness=4000, predelay=0.0, early=()):
    """Room impulse: exponentially decaying noise (T60 = seconds), darker as it decays."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    h = RNG.standard_normal(n) * np.exp(-6.9 * t / seconds)
    h = lp(h, brightness) * 0.6 + lp(h, brightness / 4) * 0.4
    h[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    for dt, g in early:
        k = int(dt * SR)
        if k < n: h[k] += g * np.abs(h).max() * 4
    h = np.concatenate([np.zeros(int(predelay * SR)), h])
    return h / np.sqrt(np.sum(h ** 2))


def reverb(x, seconds, wet=0.3, brightness=4000, predelay=0.01, early=()):
    h = ir(seconds, brightness, predelay, early)
    y = signal.fftconvolve(np.concatenate([x, np.zeros(len(h))]), h)[:len(x) + len(h)]
    d = np.concatenate([x, np.zeros(len(h))])
    y = y * (rms(d) / (rms(y) + 1e-12))
    out = d * (1 - wet) + y * wet
    # trim the silent end
    env = np.abs(out); last = np.nonzero(env > db(-70) * env.max())[0]
    return out[: (last[-1] + 1) if len(last) else len(out)]


def loop(x, xfade=2.0):
    """Seamless loop: the tail is crossfaded (equal power) into the head."""
    n = int(xfade * SR)
    body, tail = x[: len(x) - n].copy(), x[len(x) - n:]
    t = np.linspace(0, np.pi / 2, n)
    body[:n] = body[:n] * np.sin(t) + tail * np.cos(t)
    return body


def mix(length, *layers):
    """layers: (signal, start_seconds, gain_db)"""
    out = np.zeros(int(length * SR))
    for x, at, g in layers:
        i = int(at * SR)
        if i >= len(out): continue
        k = min(len(x), len(out) - i)
        out[i:i + k] += x[:k] * db(g)
    return out


def pad(x, seconds):
    return np.concatenate([x, np.zeros(int(seconds * SR))])


def event(sid, at, length, pre=0.01):
    """One event cut from a performance, with a short pre-roll and a natural fade out."""
    return fade(cut(sid, at, at + length, pre=pre), 0.003, min(0.08, length * 0.4))


def phone_line(x, drive=1.0):
    """A long-distance POTS line heard through a 1990s cordless handset earpiece."""
    y = bp(x, 300, 3400, 4)
    y = biquad(y, "peak", 1800, 4, 1.2)
    y = np.tanh(y * 2.2 * drive) / np.tanh(2.2 * drive)
    mu = 255.0                                   # G.711 mu-law companding, 8-bit
    c = np.sign(y) * np.log1p(mu * np.abs(np.clip(y, -1, 1))) / np.log1p(mu)
    c = np.round(c * 127) / 127
    y = np.sign(c) * (np.power(1 + mu, np.abs(c)) - 1) / mu
    return bp(y, 300, 3400, 2)


def line_noise(seconds, level=-46):
    """Real line crackle (BigSoundBank 0313, radio crackle) under a hum, band-limited."""
    c = src("0313")
    n = int(seconds * SR)
    reps = int(np.ceil(n / len(c))) + 1
    c = np.tile(loop(c, 0.3), reps)[:n]
    hum = lp(src("0064")[: len(c)] if len(src("0064")) >= n else np.tile(src("0064"), reps)[:n], 400)
    c = lp(bp(c, 400, 3000), 3200, 8)          # the source has an 11.6 kHz whistle; keep it out
    y = c * db(level) / rms(c) + hum * db(level - 8) / (rms(hum) + 1e-9)
    return y


def monitor_speaker(x, drive=2.5):
    """A 1990s 49 MHz baby-monitor receiver: a 5 cm speaker, AGC and FM squelch grit."""
    y = bp(x, 450, 3200, 4)
    y = biquad(y, "peak", 2400, 6, 2.0)
    y = np.tanh(y * drive) / np.tanh(drive)
    return bp(y, 400, 3600, 2)


def through_wall(x, cutoff=700):
    return biquad(lp(x, cutoff, 4), "low", 120, 3)


def tone(freqs, seconds, level=-12):
    t = np.arange(int(seconds * SR)) / SR
    y = sum(np.sin(2 * np.pi * f * t) for f in freqs) / len(freqs)
    return y * db(level) * np.sqrt(2)


def wow_flutter(x, wow=0.0025, flutter=0.0006):
    """Reel-to-reel speed drift: 0.55 Hz wow and 9 Hz flutter, as a time-varying delay."""
    n = len(x); t = np.arange(n) / SR
    drift = wow * np.sin(2 * np.pi * 0.55 * t + 0.7) + flutter * np.sin(2 * np.pi * 9.1 * t)
    pos = np.cumsum(1 + drift)
    pos = np.clip(pos, 0, n - 2)
    i = pos.astype(int); f = pos - i
    return x[i] * (1 - f) + x[i + 1] * f


def write(sub, name, x, peak=-3.0, rms_target=None):
    x = hp(x, 25)
    nz = np.nonzero(np.abs(x) > 1e-5)[0]
    if len(nz) and "/amb/" not in f"/{sub}/": x = x[: nz[-1] + int(0.01 * SR)]
    x = norm_rms(x, rms_target, peak) if rms_target is not None else norm(x, peak)
    path = os.path.join(AUDIO, sub, name + ".wav")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    print(f"  {sub}/{name}.wav  {len(x) / SR:5.2f}s")


RECIPES = {}
def recipe(fn):
    RECIPES[fn.__name__] = fn
    return fn


# ================================================================ STORM (amb)

@recipe
def rain_window():
    """Rain on the glass, heard from inside. 1295 is rain on a windshield, recorded from inside
    the car: the same hard, close, ticking glass. A little body is added for the 1950s
    double-hung sash, and the car's cabin resonance is cut."""
    x = cut("1295", 4, 52)
    x = hp(x, 90); x = biquad(x, "peak", 180, -4, 0.9); x = biquad(x, "peak", 3500, 2, 0.8)
    x = lp(x, 11000)
    write("amb", "rain_window", loop(x, 3.0), rms_target=-22)


@recipe
def rain_roof():
    """Rain on the shingles, heard through the ceiling and the attic: concrete-rain hiss
    (1289) and a terrace downpour (1019) under a steep low-pass, so it is felt more than heard."""
    a = cut("1289", 6, 56); b = cut("1019", 30, 80)
    x = a * 0.6 / rms(a) + b * 0.4 / rms(b)
    x = through_wall(x, 1400); x = biquad(x, "peak", 300, 2, 0.7)
    write("amb", "rain_roof", loop(x, 3.0), rms_target=-22)


@recipe
def rain_open():
    """Outside: the yard and the road, a downpour with puddles (1019 and 1290), full band."""
    a = cut("1019", 80, 130); b = cut("1290", 10, 60)
    x = a * 0.65 / rms(a) + b * 0.35 / rms(b)
    write("amb", "rain_open", loop(hp(x, 60), 3.0), rms_target=-20)


@recipe
def gutter_drip():
    """The broken downspout over the back step. It is irregular on purpose: water collects and
    lets go. Drops come from two real takes (a metal pan, 1382, and water drops, 1384),
    placed by a slow random walk."""
    pan = [event("1382", t, 0.25) for t in (0.12, 1.06, 2.01, 2.95, 4.86, 5.81, 8.72, 10.68)]
    drop = [event("1384", t, 0.25) for t in (0.16, 1.59, 3.02, 4.45, 7.31, 11.63, 14.52)]
    length = 30.0; t = 0.2; layers = []; rate = 0.8
    while t < length - 0.5:
        pool = pan if RNG.random() < 0.55 else drop
        d = speed(pool[RNG.integers(len(pool))], RNG.uniform(0.88, 1.08))
        layers.append((d, t, RNG.uniform(-9, 0)))
        rate = np.clip(rate + RNG.normal(0, 0.25), 0.35, 1.6)
        t += rate * RNG.uniform(0.6, 1.4)
        if RNG.random() < 0.08: t += RNG.uniform(1.5, 3.0)   # the gutter holding its breath
    x = mix(length, *layers)
    bed = hp(cut("1290", 20, 50), 200) * 0.04
    x = reverb(x + bed[: len(x)], 0.6, 0.18, 6000)[: len(x)]
    write("amb", "gutter_drip", loop(x, 0.4))


def _thunder(name, sid, a, b, dist):
    x = cut(sid, a, b)
    if dist == "far":
        x = lp(x, 380, 4); x = reverb(x, 4.5, 0.45, 600, 0.05)
    elif dist == "mid":
        x = lp(x, 1100, 2); x = biquad(x, "low", 90, 3); x = reverb(x, 3.0, 0.3, 1500, 0.03)
    else:
        x = biquad(x, "low", 70, 4); x = lp(x, 2600, 2)
        # the house answers a close strike: the sashes buzz in their frames for a second
        r = lp(hp(cut("0319", 0.35, 1.5), 300), 3000)
        pk = np.argmax(np.abs(x)) / SR
        x = x + mix(len(x) / SR, (r, pk + 0.02, -8), (speed(r, 0.93), pk + 0.09, -13))
        x = reverb(x, 1.8, 0.15, 2500, 0.01)
    write("amb", name, fade(x, 0.02, 1.5))


@recipe
def thunder():
    _thunder("thunder_near_1", "3180", 0.0, 12.9, "near")      # fast onset, close
    _thunder("thunder_near_2", "3179", 0.3, 13.8, "near")
    _thunder("thunder_mid_1", "3116", 0.2, 21.9, "mid")
    _thunder("thunder_mid_2", "3115", 0.3, 17.2, "mid")
    _thunder("thunder_far_1", "3184", 1.6, 30.0, "far")        # long, low rolling
    _thunder("thunder_far_2", "2718", 0.2, 16.0, "far")
    _thunder("thunder_far_3", "3113", 0.8, 5.0, "far")


@recipe
def wind():
    # bed: wind heard from inside a house (1714), steady, 60 s
    x = cut("1714", 10, 75)
    write("amb", "wind_bed", loop(biquad(x, "low", 100, 2), 4.0), rms_target=-22)
    # eaves: the whistle at the gable vent (0155), band-limited so it sits in the attic
    x = cut("0155", 0, 43)
    x = bp(x, 250, 4000); x = reverb(x, 0.9, 0.15, 3000)[: int(40 * SR)]
    write("amb", "wind_eaves", loop(x, 3.0), rms_target=-22)
    # gusts: the loudest windows of the strong-wind takes, shaped as a swell and a release
    for k, (sid, a, b) in enumerate((("0154", 0.5, 8.5), ("0146", 50.0, 57.0), ("0155", 17.0, 24.5)), 1):
        x = cut(sid, a, b); n = len(x)
        env = np.interp(np.arange(n), [0, n * 0.35, n * 0.55, n], [0, 1, 0.9, 0]) ** 1.5
        x = biquad(x * env, "low", 120, 3)
        write("amb", f"wind_gust_{k}", fade(x, 0.2, 0.5))


# ================================================================ ICE

@recipe
def ice():
    ticks = [("2205", 0.41, 0.12), ("2205", 0.64, 0.14), ("2205", 1.14, 0.16), ("2207", 0.07, 0.35)]
    for k, (sid, a, l) in enumerate(ticks, 1):
        x = hp(event(sid, a, l), 900)
        x = reverb(x, 0.35, 0.12, 8000)
        write("sfx", f"ice_tick_{k}", x, peak=-6)
    # the car door cracking out of its ice seal
    x = mix(1.8, (cut("2206", 0.1, 1.2), 0.0, 0), (cut("2207", 0.05, 0.9), 0.32, -3))
    write("sfx", "ice_crack", fade(x, 0.002, 0.2))
    # a limb going in the dark, out past the road
    s1 = event("1299", 3.70, 0.4); s2 = event("1299", 1.10, 0.3)
    x = mix(2.2, (s1, 0.0, 0), (s2, 0.2, -6), (hp(cut("2206", 0.3, 1.0), 600), 0.05, -8))
    x = reverb(lp(x, 3000), 2.5, 0.4, 2000, 0.06)
    write("sfx", "ice_branch", fade(x[: int(2.0 * SR)], 0.002, 0.4))


@recipe
def window_rattle():
    """A sash loose in its frame when a gust leans on it: a knock on glass, cut short and
    repeated two or three times at irregular spacing, as the pressure pulses."""
    g1 = hp(cut("0319", 0.35, 0.75), 200); g2 = hp(cut("0320", 0.12, 0.52), 200)
    x = mix(1.4, (g1, 0.0, -2), (speed(g2, 1.05), 0.11, -6), (speed(g1, 0.96), 0.31, -9))
    write("sfx", "window_rattle_1", fade(lp(x, 5000), 0.002, 0.3), peak=-6)
    x = mix(1.6, (g2, 0.0, -3), (speed(g1, 1.04), 0.07, -4), (g2, 0.19, -10), (speed(g1, 0.98), 0.45, -12))
    write("sfx", "window_rattle_2", fade(lp(x, 5000), 0.002, 0.3), peak=-6)


# ================================================================ HOUSE

@recipe
def footsteps():
    for k, t in enumerate((2.04, 4.89, 5.76, 8.65), 1):
        write("sfx", f"step_wood_{k}", fade(cut("1515", t - 0.02, t + 0.33), 0.002, 0.08))
    for k, (sid, a, l) in enumerate((("0518", 7.40, 0.62), ("3055", 0.10, 0.62), ("0518", 8.30, 0.62)), 1):
        x = fade(cut(sid, a, a + l), 0.004, 0.12)
        write("sfx", f"step_creak_{k}", x, peak=-6)
    for k, t in enumerate((1.53, 0.71, 2.31), 1):      # fieldstone cellar floor
        x = fade(cut("0606", t - 0.02, t + 0.2), 0.002, 0.05)
        x = reverb(x, 0.7, 0.18, 3000, 0.008)[: int(0.35 * SR)]
        write("sfx", f"step_stone_{k}", fade(x, 0.001, 0.08))


@recipe
def doors():
    write("sfx", "door_close", fade(cut("1704", 2.55, 3.45), 0.01, 0.15))
    write("sfx", "door_latch", fade(cut("0037", 2.29, 2.50), 0.002, 0.05))
    write("sfx", "knock_once", fade(cut("0374", 4.05, 4.55), 0.002, 0.15))
    write("sfx", "switch", fade(cut("0321", 0.25, 0.36), 0.001, 0.03))        # 1950s wall toggle
    write("sfx", "torch_click", fade(cut("0036", 1.03, 1.12), 0.001, 0.03))  # flashlight slide switch
    write("sfx", "cloth_take", fade(cut("0013", 0.82, 1.42), 0.01, 0.15), peak=-5)
    write("sfx", "cloth_drop", fade(cut("0013", 6.80, 7.40), 0.005, 0.15), peak=-5)


@recipe
def house_settle():
    """The frame giving a little in the cold: floor squeaks (0518) heard from another room."""
    x = cut("0518", 7.35, 9.9)
    x = reverb(through_wall(x, 1800), 0.9, 0.25, 2000)[: int(2.5 * SR)]
    write("sfx", "house_settle", fade(x, 0.05, 0.5))


@recipe
def furnace_tick():
    """Sheet-metal ductwork ticking as it cools in the cellar: a small tap on a tin can (0248)."""
    x = mix(0.6, (cut("0248", 0.39, 0.52), 0, 0))
    x = reverb(lp(x, 4500), 0.5, 0.3, 3000, 0.004)[: int(0.6 * SR)]
    write("sfx", "furnace_tick", fade(x, 0.001, 0.2))


@recipe
def train_creak():
    """The freight on the Pennsylvania line, two miles south: a real crossing (3341) and horn
    (2847), heard through rain and distance."""
    x = mix(9.0, (cut("3341", 6.0, 15.0), 0, 0), (cut("2847", 0.0, 3.0), 1.2, -4))
    x = lp(x, 900, 4); x = reverb(x, 3.5, 0.5, 900, 0.08)[: int(9 * SR)]
    write("sfx", "train_creak", fade(x, 1.5, 3.0))


@recipe
def concentrator():
    """The home oxygen concentrator in Mary's room: a compressor and fan (0125 ventilation,
    0064 transformer hum), and the sieve bed's exhaust every 3 s (an air leak, 1486, gated)."""
    fan = cut("0125", 0.5, 9.5)
    n = len(fan)
    hum = np.tile(src("0064"), 2)[:n]
    puff = lp(hp(cut("1486", 2.0, 2.6), 900), 6000, 6)
    puffs = mix(n / SR, *[(fade(puff, 0.05, 0.35), t, -6) for t in np.arange(0.4, n / SR, 3.0)])
    x = lp(fan, 3500) * 0.7 / rms(fan) + hum * 0.25 / rms(hum) + puffs * 0.18 / (rms(puffs) + 1e-9)
    x = biquad(x, "peak", 120, 3, 1.0)
    write("amb", "concentrator", loop(x, 1.0), rms_target=-19)


@recipe
def monitor_hiss():
    """The baby-monitor receiver with no one talking: carrier hiss and crackle (0313) through
    its speaker, low and constant."""
    c = np.tile(loop(src("0313"), 0.3), 4)[: int(10 * SR)]
    x = monitor_speaker(c * 0.5, 1.5)
    write("amb", "monitor_hiss", loop(x, 0.5), rms_target=-20)


@recipe
def arc_crackle():
    """Iced power line arcing at the pole by the road: short welds (0952) and a shock (0134)."""
    x = mix(1.2, (cut("0952", 2.75, 3.6), 0, 0), (cut("0134", 4.0, 4.6), 0.35, -6))
    write("sfx", "arc_crackle", fade(bp(x, 200, 9000), 0.002, 0.2))


# ================================================================ BREATH

@recipe
def breaths():
    # Mary: a real woman's breathing (1345), slowed (she is 87 and at rest), dulled by the bed
    w = speed(cut("1345", 3.0, 6.0), 0.86)
    write("amb", "mary_breath_normal", fade(lp(w, 3500), 0.05, 0.3)[: int(3.15 * SR)])
    g = speed(cut("1345", 3.2, 4.7), 0.8)
    write("amb", "mary_breath_agonal", fade(lp(g, 3000), 0.01, 0.4)[: int(2.05 * SR)])
    # the death rattle: secretions in the throat, under the same breath (a gurgling sink, 1026)
    r = speed(cut("1345", 6.2, 9.0), 0.84)
    gur = lp(cut("1026", 0.4, 4.0), 700, 4)
    x = mix(3.35, (lp(r, 3000), 0, 0), (gur, 0.15, -10))
    write("amb", "mary_breath_rattle", fade(x, 0.05, 0.3))
    # the breath at Paul's left ear: a close-miked man breathing (2195), slowed and very near
    x = speed(cut("2195", 0.15, 3.6), 0.9)
    write("sfx", "breath_left_ear", fade(biquad(x, "low", 200, 4), 0.1, 0.4)[: int(3.85 * SR)])
    # the 1943 cellar: a five-year-old's breath caught in the dark, the unvoiced in-breath
    # between two sobs (2552 at 3.9 s), with nothing of the crying left in it
    x = fade(cut("2552", 3.88, 4.62), 0.004, 0.18)
    write("sfx", "girl_gasp", fade(reverb(x, 0.8, 0.22, 3000, 0.006), 0.003, 0.25))


# ================================================================ PHONE AND MACHINE

def ringback_cycle():
    return np.concatenate([fade(tone((440, 480), 2.0, -14), 0.01, 0.01), np.zeros(SR)])


@recipe
def phone():
    # eleven digits to Pittsburgh on the handset's tone pad: 1 412 363 0198, then the pause
    keys = {c: str(3392 + i) for i, c in enumerate("1234567890")}
    digits = "14123630198"; layers = []; t = 0.15
    for k, d in enumerate(digits):
        layers.append((fade(cut(keys[d], 0.0, 0.2), 0.002, 0.01) * 0.6, t, 0))
        t += 0.24 + (0.25 if k in (0, 3, 6) else 0.0) + RNG.uniform(0, 0.06)
    x = mix(4.5, *layers)
    x = phone_line(x, 0.6) + line_noise(4.5, -48)
    x = x + mix(4.5, (phone_line(hp(cut("0321", 0.79, 0.86), 500)), t + 0.4, -12))  # switching
    write("sfx", "phone_dial", fade(x, 0.002, 0.05), peak=-6)
    write("sfx", "phone_ringback", phone_line(ringback_cycle()) + line_noise(3.0, -46), peak=-8)
    x = phone_line(tone((350, 440), 6.0, -14)) + line_noise(6.0, -48)
    write("sfx", "phone_dial_tone", fade(x, 0.01, 0.1), peak=-8)
    write("sfx", "phone_click", phone_line(fade(cut("0321", 1.27, 1.40), 0.001, 0.04)) + line_noise(0.13, -50), peak=-6)
    # the handset back on its wall base: a plastic key thunk (0565, cassette play key)
    write("sfx", "phone_hangup", fade(cut("0565", 11.58, 12.05), 0.002, 0.1))
    # the ice takes the line: crackle swelling, a hard click, then nothing but a faint hum
    c = phone_line(np.tile(src("0313"), 2)[: int(1.6 * SR)], 1.6)
    c = c * np.interp(np.arange(len(c)), [0, len(c) * 0.7, len(c)], [0.3, 1, 1])
    k = phone_line(fade(cut("0321", 1.77, 1.86), 0.001, 0.03))
    hum = phone_line(lp(np.tile(src("0064"), 1)[: int(2.5 * SR)], 300)) * 0.05
    x = mix(4.0, (c, 0, 0), (k, 1.6, 4), (fade(hum, 0.3, 1.5), 1.65, -20), (fade(line_noise(2.3, -40), 0.2, 1.2), 1.66, -14))
    write("sfx", "phone_line_dies", x, peak=-6)
    # the dead line at 3 AM, and on it, someone breathing slowly. Mary's room has no phone.
    b = speed(cut("1345", 9.0, 13.5), 0.8)
    x = phone_line(b * 0.5) + line_noise(len(b) / SR, -44)
    write("sfx", "phone_breath", fade(x, 0.4, 0.6), peak=-8)


@recipe
def machine():
    """A 1990s microcassette answering machine on the kitchen counter."""
    write("sfx", "machine_beep", fade(lp(cut("1616", 0.0, 0.5), 5000), 0.003, 0.03))
    write("sfx", "machine_click", fade(cut("0570", 13.92, 14.40), 0.002, 0.1))
    write("sfx", "machine_rewind", fade(cut("0566", 0.0, 2.95), 0.01, 0.12))


# ================================================================ MONITOR AND GUNS

@recipe
def monitor():
    s = np.tile(src("0313"), 2)
    x = monitor_speaker(s[: int(0.7 * SR)], 3.0)
    write("sfx", "monitor_squelch", fade(x, 0.002, 0.15))
    x = monitor_speaker(phone_line(tone((350, 440), 5.0, -14)), 2.0) + monitor_speaker(s[: int(5 * SR)], 1.0) * 0.25
    write("sfx", "monitor_dial_tone", fade(x, 0.02, 0.4), peak=-8)
    shot = cut("0532", 1.30, 2.40)
    x = mix(1.6, (monitor_speaker(shot, 6.0), 0.05, 0), (monitor_speaker(s[: int(1.6 * SR)], 2.0), 0, -16))
    write("sfx", "shotgun_monitor", fade(x, 0.001, 0.3))
    # the same shot, the real one, from the Pruitt house a quarter mile up the road in the storm
    x = lp(shot, 1300, 4); x = biquad(x, "low", 80, 4)
    x = reverb(pad(x, 0.1), 3.2, 0.55, 900, 0.12, early=((0.42, 0.5), (0.9, 0.3)))
    write("sfx", "shotgun_real", fade(x, 0.002, 1.0))


# ================================================================ FUSE BOX, TUB, OXYGEN, CAR

@recipe
def fuse():
    write("sfx", "fuse_can", fade(cut("0246", 0.0, 1.2), 0.002, 0.2))
    # a porcelain plug fuse turning in its socket: gritty ceramic-on-brass, three quarter-turns
    grains = [("2205", 0.23, 0.05), ("2205", 0.31, 0.04), ("2205", 0.82, 0.04), ("2205", 1.04, 0.04), ("2207", 0.59, 0.05)]
    layers = []
    for turn in range(3):
        for g in range(5):
            sid, a, l = grains[RNG.integers(len(grains))]
            layers.append((speed(event(sid, a, l, 0.002), 0.55), turn * 0.38 + g * 0.05 + RNG.uniform(0, 0.02), RNG.uniform(-10, 0)))
    x = lp(mix(1.3, *layers), 3500)
    write("sfx", "fuse_unscrew", fade(reverb(x, 0.3, 0.1, 3000), 0.002, 0.15), peak=-6)
    x = mix(0.8, (cut("1092", 0.28, 0.9), 0, 0), (lp(cut("0540", 0.18, 0.6), 1500), 0.005, -4))
    write("sfx", "fuse_thunk", fade(reverb(x, 0.5, 0.15, 2500), 0.001, 0.2))


@recipe
def water():
    # the tub filling, a long steady pour (0175) from the middle of the take
    x = cut("0175", 60, 100)
    write("sfx", "tap_running", loop(x, 2.0), rms_target=-20)
    # the tap shut: the last of the flow and the squeal of the old valve (0652)
    write("sfx", "tap_close", fade(cut("0652", 9.4, 11.4), 0.3, 0.4))
    write("sfx", "water_reach", fade(cut("0192", 11.4, 13.4), 0.05, 0.4))
    # knocking from under the bathwater: two knocks (0095) heard through cast iron and water
    k = cut("0095", 0.50, 0.95)
    x = mix(1.6, (k, 0, 0), (speed(k, 0.97), 0.34, -2))
    x = lp(x, 650, 4); x = biquad(x, "peak", 230, 8, 6.0); x = biquad(x, "peak", 470, 4, 5.0)
    write("sfx", "tub_knock", fade(reverb(x, 0.6, 0.2, 1200), 0.002, 0.3))


@recipe
def oxygen():
    x = biquad(lp(hp(cut("1486", 3.0, 13.0), 1500), 10000, 6), "peak", 13700, -18, 8.0)
    write("sfx", "o2_hiss", loop(x, 1.0), rms_target=-24)
    write("sfx", "valve_turn", fade(cut("0837", 1.95, 3.2), 0.01, 0.2))


@recipe
def car():
    # the frozen driver's door: ice breaking along the seal as the latch lets go (1526, 2206)
    x = mix(1.6, (cut("1526", 0.05, 0.9), 0, 0), (hp(cut("2206", 0.1, 1.2), 400), 0.12, -2))
    write("sfx", "car_door_ice", fade(x, 0.002, 0.3))
    # a dead battery: the starter solenoid clicks and nothing turns (two relay clicks, 0540)
    c = lp(cut("0540", 3.07, 3.30), 3000)
    write("sfx", "starter_click", fade(mix(0.9, (c, 0, 0), (speed(c, 1.03), 0.45, -3)), 0.001, 0.2))


@recipe
def cellar():
    # the candle in its tin holder, knocked off the cellar step onto fieldstone (0248, 0403)
    x = mix(1.2, (cut("0248", 0.0, 0.35), 0, 0), (lp(cut("0403", 2.0, 2.7), 4000), 0.12, -8))
    write("sfx", "candle_drop", fade(reverb(x, 0.8, 0.25, 3000), 0.001, 0.3))
    # a page lifted and folded open (0785)
    write("sfx", "paper", fade(cut("0785", 13.5, 14.6), 0.01, 0.2), peak=-5)


# ================================================================ MUSIC

# "Hajaj, búvaj", as Zuzana Orrisová's music box played it, recorded on Walter's 1962 reel.
# E Aeolian, 3/4, one note per syllable of the first verse, then the second line again.
MELODY = [  # (midi, beats)
    (71, 1), (69, 1), (67, 1), (69, 2), (64, 1),        # Ha-jaj, bú-vaj, môj
    (67, 1), (66, 1), (64, 1), (66, 3),                 # sy-ná-čku
    (71, 1), (69, 1), (67, 1), (69, 2), (64, 1),        # va-rím ti ja
    (67, 1), (66, 1), (62, 1), (64, 3),                 # po-lie-voč-ku
    (64, 1), (67, 1), (71, 1), (72, 2), (71, 1),        # bu-dem ťa ja
    (69, 1), (67, 1), (66, 1), (67, 3),                 # ko-lí-sa-vať
    (71, 1), (69, 1), (67, 1), (66, 2), (62, 1),        # bu-de sa ti
    (64, 1), (66, 1), (67, 1), (64, 3),                 # dob-re spá-vať
]
BOX = {60: "1867", 63: "1869", 65: "1870", 67: "1871", 70: "1866"}   # real music-box notes


@recipe
def lullaby_reel():
    notes = {m: cut(s, 0.0) for m, s in BOX.items()}
    beat = 60 / 72
    def note(m):
        base = min(notes, key=lambda b: abs(m - b))      # nearest real note, varispeed the rest
        x = notes[base]
        return speed(x, 2 ** ((m - base) / 12)) if m != base else x
    layers = []; t = 1.8
    for rep in range(2):
        for k, (m, beats) in enumerate(MELODY):
            slow = 1.0 + (0.012 * k if rep == 1 else 0.0)  # the spring running down
            layers.append((fade(note(m), 0.001, 0.4), t, RNG.uniform(-2.5, 0)))
            t += beats * beat * slow
        t += 2 * beat
    length = t + 4.0
    box = reverb(mix(length, *layers), 1.1, 0.22, 5000, 0.004)
    box = np.pad(box, (0, max(0, int(length * SR) - len(box))))[: int(length * SR)]
    tape = wow_flutter(box)
    tape = lp(bp(tape, 70, 9000), 8000)
    hiss = cut("0565", 1.0, 11.0); hiss = np.tile(loop(hiss, 0.3), int(np.ceil(length / 9.7)) + 1)[: len(tape)]
    hiss = lp(hp(hiss, 1500), 7000, 6); hiss = hiss * db(-44) / rms(hiss)
    head = mix(length, (cut("0565", 11.55, 12.1), 0.2, -6))          # the play key going down
    x = tape * db(-6) / (np.abs(tape).max() + 1e-9) + hiss + head * 0.3
    x = x * np.interp(np.arange(len(x)), [0, int(1.5 * SR), len(x) - int(4 * SR), len(x)], [0.6, 1, 1, 0])
    write("music", "lullaby_reel", x, peak=-4)


def main():
    words = sys.argv[1:]
    for name, fn in RECIPES.items():
        if words and not any(w in name or w in (fn.__doc__ or "") for w in words):
            continue
        print(name)
        fn()


if __name__ == "__main__":
    main()
