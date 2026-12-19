#!/usr/bin/env python3
"""The other figures of the house, lofted the same way as the Sweetheart (tools/make_sweetheart.py)
so that everything human in Mary shares one construction and one silhouette language:

    python3 tools/make_figures.py

- game/assets/models/young_mary.glb: Mary at 12, in 1943 (STORY_BIBLE.md section 5, Stage IV).
  1.47 m. A wool coat to below the knee over a dress, thin bare shins, school shoes, plaits
  pinned up. Seen only from behind, by one candle, on the cellar stairs. Her right arm is raised,
  holding her mother's hand mirror up beside her face; her left hand holds the candle low.
- Paul's body was a lofted figure here (paul_body.glb) until R16-7 (ROADMAP D-81); it is now
  tools/make_paul.py's skinned MakeHuman man, game/assets/models/paul.glb.

Origin at the feet, facing +Z (as the Sweetheart). One primitive each, smooth normals.
"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sweetheart import loft, normals, outward, write_glb, SEG  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "game", "assets", "models")

# (height, half width x, half depth z, forward offset z, fold amplitude)
YOUNG_MARY = [
    (0.00, 0.000, 0.000, 0.03, 0.0),
    (0.00, 0.050, 0.090, 0.03, 0.0),     # shoes (two feet read as one at this light)
    (0.07, 0.110, 0.080, 0.02, 0.0),
    (0.10, 0.075, 0.045, 0.00, 0.0),     # shins
    (0.38, 0.085, 0.050, 0.00, 0.0),
    (0.42, 0.190, 0.150, 0.00, 0.010),   # coat hem, below the knee
    (0.75, 0.165, 0.125, 0.00, 0.006),
    (0.92, 0.140, 0.100, 0.00, 0.003),   # waist (belted coat)
    (1.05, 0.155, 0.105, 0.005, 0.0),
    (1.17, 0.175, 0.100, 0.01, 0.0),     # shoulders, a child's
    (1.22, 0.110, 0.080, 0.015, 0.0),    # coat collar
    (1.25, 0.045, 0.045, 0.02, 0.0),     # neck
    (1.29, 0.075, 0.085, 0.025, 0.0),    # head
    (1.36, 0.088, 0.098, 0.025, 0.0),
    (1.42, 0.084, 0.095, 0.02, 0.0),
    (1.46, 0.060, 0.070, 0.015, 0.0),    # pinned plaits on top
    (1.47, 0.000, 0.000, 0.015, 0.0),
]


def ym_arms():
    # Right arm raised: shoulder, elbow out to the side, hand by her right cheek with the mirror.
    right = [(1.15, 0.0, 0.0, 0.0, 0.0), (1.15, 0.040, 0.040, 0.0, 0.0), (1.05, 0.040, 0.040, 0.06, 0.0),
             (1.20, 0.035, 0.035, 0.10, 0.0), (1.33, 0.030, 0.030, 0.11, 0.0), (1.35, 0.0, 0.0, 0.11, 0.0)]
    left = [(1.15, 0.0, 0.0, 0.0, 0.0), (1.15, 0.040, 0.040, 0.0, 0.0), (0.95, 0.038, 0.038, 0.04, 0.0),
            (0.82, 0.032, 0.032, 0.12, 0.0), (0.80, 0.025, 0.025, 0.16, 0.0), (0.79, 0.0, 0.0, 0.16, 0.0)]
    return [(right, 0.175), (left, -0.175)]


def mirror_disc():
    # Her mother's hand mirror: a 9 cm disc on a short handle, by her right cheek, facing back
    # over her shoulder (toward -Z, toward whoever is behind her).
    return [(1.37, 0.0, 0.0, 0.0, 0.0), (1.37, 0.012, 0.012, 0.0, 0.0), (1.42, 0.012, 0.012, 0.0, 0.0),
            (1.42, 0.045, 0.006, 0.0, 0.0), (1.51, 0.045, 0.006, 0.0, 0.0), (1.51, 0.0, 0.0, 0.0, 0.0)]


def assemble(parts):
    P, I, base = [], [], 0
    for prof, x in parts:
        p, i = loft(prof, x)
        i = outward(p, i, x, prof)
        P.append(p)
        I.append(i + base)
        base += len(p)
    p = np.concatenate(P)
    i = np.concatenate(I).astype(np.uint32)
    return p, normals(p, i), i


def build_young_mary():
    return assemble([(YOUNG_MARY, 0.0)] + ym_arms() + [(mirror_disc(), 0.135)])


if __name__ == "__main__":
    os.makedirs(MODELS, exist_ok=True)
    write_glb(*build_young_mary(), os.path.join(MODELS, "young_mary.glb"))
