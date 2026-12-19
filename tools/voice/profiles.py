"""Character voice profiles for Kokoro-82M plus the humaniser.

voices:   list of (kokoro_voice, weight). Style vectors are blended linearly, which gives
          each character a voice that is not any stock Kokoro voice.
speed:    Kokoro speaking rate (1.0 = default).
pitch:    pitch factor applied after synthesis (0.9 = about 1.8 semitones down).
jitter / shimmer / tremor_hz / tremor_depth / breathiness: see humanize.py.
nerve:    if True, the variant (steady / shaken / breaking) scales the instability.
channel:  default output channel: "room", "phone", "monitor_crosstalk", "microcassette", "close".

Honest limits (see tools/voice/README.md): Kokoro has no elderly or child voices and no
non-verbal sounds, so age and childhood are approximated with Praat PSOLA (pitch, vocal-tract length, melody range,
tremor), and breaths are cut from real recordings (humanize.real_breath). Final key lines should be recorded by human actors.
"""

PROFILES = {
    "paul": {
        "voices": [("am_michael", 0.6), ("am_fenrir", 0.4)],
        "speed": 0.9, "pitch": 0.95,
        "jitter": 0.005, "shimmer": 0.06, "tremor_hz": 0.0, "tremor_depth": 0.0,
        "breathiness": 0.05, "nerve": True, "channel": "room", "breath_level": 0.10,
        "body": "male", "formant": 1.0, "range": 0.85, "jitter_st": 0.08,
    },
    "mary": {
        "voices": [("af_heart", 0.5), ("bf_emma", 0.5)],
        "speed": 0.78, "pitch": 0.88,
        "jitter": 0.012, "shimmer": 0.14, "tremor_hz": 5.2, "tremor_depth": 0.012,
        "breathiness": 0.30, "nerve": False, "channel": "room", "breath_level": 0.09,
        "body": "female", "formant": 0.97, "range": 1.2, "tremor_st": 0.35, "jitter_st": 0.22,
    },
    "tess": {
        "voices": [("af_nicole", 0.5), ("af_bella", 0.5)],
        "speed": 0.98, "pitch": 0.97,
        "jitter": 0.005, "shimmer": 0.06, "tremor_hz": 0.0, "tremor_depth": 0.0,
        "breathiness": 0.06, "nerve": False, "channel": "phone", "breath_level": 0.10,
        "body": "female", "formant": 1.0, "range": 1.05, "jitter_st": 0.06,
    },
    "earl": {
        "voices": [("am_adam", 0.5), ("bm_george", 0.5)],
        "speed": 0.82, "pitch": 0.9,
        "jitter": 0.010, "shimmer": 0.12, "tremor_hz": 4.6, "tremor_depth": 0.008,
        "breathiness": 0.12, "nerve": False, "channel": "monitor_crosstalk", "breath_level": 0.08,
        "body": "male", "formant": 0.98, "range": 0.9, "tremor_st": 0.25, "jitter_st": 0.18,
    },
    "sweetheart": {
        # Paul's own voice, whispered, with alarm-range roughness and an octave-down shadow.
        "voices": [("am_michael", 0.6), ("am_fenrir", 0.4)],
        "speed": 0.72, "pitch": 0.93,
        "jitter": 0.004, "shimmer": 0.05, "tremor_hz": 0.0, "tremor_depth": 0.0,
        "breathiness": 0.0, "nerve": False, "channel": "close", "breath_level": 0.06,
        "whisper": 0.9, "roughness_hz": 70.0, "roughness_depth": 0.3, "subharmonic": 0.3,
        "body": "male", "formant": 1.0, "range": 0.6,
    },
    "kayla": {
        "voices": [("af_sky", 0.6), ("af_heart", 0.4)],
        "speed": 0.92, "pitch": 1.22,
        "jitter": 0.006, "shimmer": 0.06, "tremor_hz": 0.0, "tremor_depth": 0.0,
        "breathiness": 0.1, "nerve": False, "channel": "close", "breath_level": 0.07,
        "roughness_hz": 70.0, "roughness_depth": 0.15,
        "body": "female", "formant": 1.14, "range": 1.3, "breath_rate": 1.25, "jitter_st": 0.1,
    },
    "kayla_teen": {
        # Kayla at fifteen, in 2006 (the ENOUGH epilogue).
        "voices": [("af_sky", 0.5), ("af_heart", 0.5)],
        "speed": 0.95, "pitch": 1.18,
        "jitter": 0.004, "shimmer": 0.05, "tremor_hz": 0.0, "tremor_depth": 0.0,
        "breathiness": 0.12, "nerve": False, "channel": "room", "breath_level": 0.08,
        "body": "female", "formant": 1.04, "range": 1.1, "breath_rate": 1.08, "jitter_st": 0.06,
    },
    "young_mary": {
        "voices": [("af_heart", 0.7), ("af_sky", 0.3)],
        "speed": 0.95, "pitch": 1.25,
        "jitter": 0.008, "shimmer": 0.08, "tremor_hz": 6.5, "tremor_depth": 0.006,
        "breathiness": 0.15, "nerve": False, "channel": "room", "breath_level": 0.10,
        "body": "female", "formant": 1.16, "range": 1.3, "tremor_st": 0.15, "breath_rate": 1.25, "jitter_st": 0.1,
    },
    "developer": {
        # The VOID room's anonymous developer: a flat, tired, ordinary voice in a small quiet room.
        "voices": [("am_eric", 0.5), ("am_liam", 0.5)],
        "speed": 0.96, "pitch": 1.0,
        "jitter": 0.004, "shimmer": 0.05, "tremor_hz": 0.0, "tremor_depth": 0.0,
        "breathiness": 0.06, "nerve": False, "channel": "room", "breath_level": 0.08,
        "body": "male", "formant": 1.02, "range": 0.8, "jitter_st": 0.05,
    },
}

# Fear scales instability. Shaken and breaking voices have more jitter and shimmer, a fast
# fear tremor (about 7 Hz), more air, and slightly higher pitch from laryngeal tension.
NERVE = {
    "steady":   {"jitter": 1.0, "shimmer": 1.0, "tremor_hz": 0.0, "tremor_depth": 0.0,   "breath": 0.0,  "pitch": 1.0,  "speed": 1.0},
    "shaken":   {"jitter": 1.8, "shimmer": 1.6, "tremor_hz": 6.8, "tremor_depth": 0.005, "breath": 0.10, "pitch": 1.02, "speed": 1.04},
    "breaking": {"jitter": 2.8, "shimmer": 2.4, "tremor_hz": 7.2, "tremor_depth": 0.010, "breath": 0.22, "pitch": 1.04, "speed": 0.96},
}

# Mary's four readings of "Who's that?". The text is the same; delivery is not.
INTONATION = {
    "recognition": {"speed": 1.05, "pitch": 1.06, "contour": "rise", "breathiness": 0.25},
    "pain":        {"speed": 0.95, "pitch": 0.97, "contour": "flat", "breathiness": 0.3},
    "fear":        {"speed": 0.85, "pitch": 1.0,  "contour": "flat", "breathiness": 0.3, "whisper": 0.85},
    "question":    {"speed": 0.8,  "pitch": 1.0,  "contour": "rise_late", "breathiness": 0.35},
}
