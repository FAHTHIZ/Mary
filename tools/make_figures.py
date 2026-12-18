#!/usr/bin/env python3
"""The other figures of the house, lofted the same way as the Sweetheart (tools/make_sweetheart.py)
so that everything human in Mary shares one construction and one silhouette language:

    python3 tools/make_figures.py

- game/assets/models/young_mary.glb: Mary at 12, in 1943 (STORY_BIBLE.md section 5, Stage IV).
  1.47 m. A wool coat to below the knee over a dress, thin bare shins, school shoes, plaits
  pinned up. Seen only from behind, by one candle, on the cellar stairs. Her right arm is raised,
  holding her mother's hand mirror up beside her face; her left hand holds the candle low.
- game/assets/models/paul_body.glb: Paul, 1.80 m, 44, in Walter's canvas work jacket. Drawn only
  in reflections (render layer reflection_only): the main camera is his eyes, so the player never
  sees him directly, but every mirror and night window in the house now shows a man standing
  where the player stands. Before this, mirrors showed the room with no one in it, which made the
  game's central image (his face in the glass, the thing behind him) impossible to stage.
  He has a head with a jaw, a nose ridge and ears, and no modelled features beyond that: at the
  lux levels in the house (0.5-5 lx at the glass) a face is a grey oval with dark sockets, and
  the strange-face illusion (research/01_FEAR_SCIENCE.md) works better on an underdescribed face.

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


PAUL = [
    (0.00, 0.000, 0.000, 0.04, 0.0),
    (0.00, 0.140, 0.150, 0.04, 0.0),     # work boots
    (0.10, 0.180, 0.130, 0.02, 0.0),
    (0.14, 0.170, 0.080, 0.00, 0.0),     # jeans, legs read as one column in the dark
    (0.50, 0.175, 0.090, 0.00, 0.004),
    (0.82, 0.185, 0.110, 0.00, 0.004),
    (0.95, 0.200, 0.125, 0.00, 0.0),     # hips, jacket hem
    (1.10, 0.195, 0.125, 0.00, 0.0),
    (1.30, 0.215, 0.135, 0.01, 0.0),     # chest
    (1.45, 0.235, 0.130, 0.01, 0.0),     # shoulders
    (1.50, 0.180, 0.110, 0.015, 0.0),
    (1.54, 0.080, 0.070, 0.02, 0.0),     # collar / neck
    (1.58, 0.060, 0.062, 0.025, 0.0),
    (1.61, 0.070, 0.085, 0.035, 0.0),    # jaw
    (1.66, 0.078, 0.098, 0.03, 0.0),
    (1.70, 0.082, 0.102, 0.025, 0.0),    # cheekbones / ears
    (1.75, 0.084, 0.104, 0.02, 0.0),     # brow
    (1.79, 0.072, 0.092, 0.012, 0.0),
    (1.80, 0.000, 0.000, 0.01, 0.0),
]


def paul_arms():
    out = []
    for side in (-1, 1):
        out.append(([(1.44, 0.0, 0.0, 0.0, 0.0), (1.44, 0.058, 0.058, 0.0, 0.0), (1.15, 0.052, 0.052, 0.02, 0.0),
                     (0.90, 0.046, 0.046, 0.05, 0.0), (0.78, 0.042, 0.042, 0.06, 0.0), (0.70, 0.0, 0.0, 0.06, 0.0)],
                    side * 0.255))
    return out


def paul_features():
    # Nose ridge (a small lofted wedge on the face) and ears.
    nose = [(1.67, 0.0, 0.0, 0.13, 0.0), (1.67, 0.012, 0.018, 0.13, 0.0), (1.74, 0.010, 0.012, 0.125, 0.0),
            (1.745, 0.0, 0.0, 0.125, 0.0)]
    ears = [([(1.67, 0.0, 0.0, 0.02, 0.0), (1.67, 0.012, 0.022, 0.02, 0.0), (1.74, 0.012, 0.024, 0.02, 0.0),
              (1.745, 0.0, 0.0, 0.02, 0.0)], s * 0.083) for s in (-1, 1)]
    return [(nose, 0.0)] + ears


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


def build_paul():
    return assemble([(PAUL, 0.0)] + paul_arms() + paul_features())


if __name__ == "__main__":
    os.makedirs(MODELS, exist_ok=True)
    write_glb(*build_young_mary(), os.path.join(MODELS, "young_mary.glb"))
    write_glb(*build_paul(), os.path.join(MODELS, "paul_body.glb"))
