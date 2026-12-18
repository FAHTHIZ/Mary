#!/usr/bin/env python3
"""Physical sanity checks on the generated house (game/scenes/house.vscene).

    python3 tools/validate_scene.py [scene]

`victus check` validates the scene format; this validates the house as a place a body has to
move through. Errors (exit 1):
  buried      an interactable whose centre is inside another solid
  unreachable an interactable no standing point can reach: no floor spot within 1.2 m where
              Paul's capsule (r 0.23 m, 1.80 m) fits and his eyes (1.68 m) are within reach
              (1.05 m, 1.65 m for Mary) of it with nothing solid in between
  stairs      treads of one flight with uneven or too tall rises (> 5 mm spread, > 0.22 m)
  doors       a door leaf narrower than 0.70 m or lower than 1.95 m
  doorway     a visible box (a phone, a picture, a shelf) standing in a door opening, within
              0.25 m either side of the closed leaf
Warnings:
  overlap     two pieces of furniture interpenetrating by more than 2 cm on every axis

Only axis-aligned boxes (rotations in 90 degree steps about Y) are treated as solids, which is
everything build_house.py makes. Doors are not obstacles for reachability (they open).
"""
import json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REACH = 1.05
REACH_MARY = 1.65
EYE = 1.68
RADIUS = 0.23
HEIGHT = 1.80
STEP = 0.22
STRUCTURE = re.compile(r"Wall|Floor|Ceiling|Rim |Roof|Window|Tread|Neighbour|Shelf|Stairwell|Porch|Foundation|Yard|Sidewalk|Street")


def qrot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    # v' = v + 2w (q x v) + 2 q x (q x v)
    cx, cy, cz = y * vz - z * vy, z * vx - x * vz, x * vy - y * vx
    cx2, cy2, cz2 = y * cz - z * cy, z * cx - x * cz, x * cy - y * cx
    return (vx + 2 * (w * cx + cx2), vy + 2 * (w * cy + cy2), vz + 2 * (w * cz + cz2))


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


class House:
    def __init__(self, path):
        data = json.loads(Path(path).read_text())
        self.ents = data["entities"]
        self.by_uuid = {e["uuid"]: e for e in self.ents}
        self.world = {}
        for e in self.ents:
            self.transform(e)
        self.solids = []      # (entity, (min, max))
        for e in self.ents:
            c = e["components"]
            col = c.get("Collider")
            if not col or col.get("is_trigger") or col.get("shape") != "box":
                continue
            box = self.aabb(e)
            if box:
                self.solids.append((e, box))

    def transform(self, e):
        if e["uuid"] in self.world:
            return self.world[e["uuid"]]
        t = e["components"].get("Transform", {})
        p = tuple(t.get("position", (0, 0, 0)))
        q = tuple(t.get("rotation", (0, 0, 0, 1)))
        s = tuple(t.get("scale", (1, 1, 1)))
        parent = e.get("parent")
        if parent and parent in self.by_uuid:
            pp, pq, ps = self.transform(self.by_uuid[parent])
            p = tuple(a + b for a, b in zip(pp, qrot(pq, tuple(x * y for x, y in zip(p, ps)))))
            q = qmul(pq, q)
            s = tuple(x * y for x, y in zip(ps, s))
        self.world[e["uuid"]] = (p, q, s)
        return self.world[e["uuid"]]

    def aabb(self, e):
        p, q, s = self.world[e["uuid"]]
        col = e["components"]["Collider"]
        size = col.get("size", [1, 1, 1])
        off = col.get("offset", [0, 0, 0])
        half = [abs(s[i] * size[i]) / 2 for i in range(3)]
        # Only rotations about Y by multiples of 90 degrees.
        x, y, z, w = q
        if abs(x) > 1e-3 or abs(z) > 1e-3:
            return None
        yaw = math.degrees(2 * math.atan2(y, w)) % 180
        if min(abs(yaw - 90), abs(yaw)) > 1:
            return None
        if abs(yaw - 90) < 1:
            half[0], half[2] = half[2], half[0]
        c = tuple(p[i] + off[i] * s[i] for i in range(3))
        return (tuple(c[i] - half[i] for i in range(3)), tuple(c[i] + half[i] for i in range(3)))

    def tags(self, e):
        return set(e["components"].get("Tags", {}).get("tags", "").split())

    def is_door(self, e):
        return "Joint" in e["components"] or "door" in self.tags(e)

    def under_player(self, e):
        while e:
            if "player" in self.tags(e):
                return True
            e = self.by_uuid.get(e.get("parent"))
        return False


def inside(p, box, shrink=0.01):
    lo, hi = box
    return all(lo[i] + shrink < p[i] < hi[i] - shrink for i in range(3))


def floor_under(house, x, z, y_from):
    """Highest solid top at (x, z) not above y_from + STEP, or None."""
    best = None
    for e, (lo, hi) in house.solids:
        if house.is_door(e):
            continue
        if lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2] and hi[1] <= y_from + STEP:
            if best is None or hi[1] > best:
                best = hi[1]
    return best


def capsule_fits(house, x, y, z, ignore):
    lo_c = (x - RADIUS, y + STEP + 0.02, z - RADIUS)   # the controller rides over a step
    hi_c = (x + RADIUS, y + HEIGHT, z + RADIUS)
    for e, (lo, hi) in house.solids:
        if e is ignore or house.is_door(e):
            continue
        if all(lo[i] < hi_c[i] - 0.005 and hi[i] > lo_c[i] + 0.005 for i in range(3)):
            return False
    return True


def segment_hits(lo, hi, a, b):
    """Does the segment a-b pass through the box (slab test)?"""
    t0, t1 = 0.0, 1.0
    for i in range(3):
        d = b[i] - a[i]
        if abs(d) < 1e-9:
            if a[i] <= lo[i] or a[i] >= hi[i]:
                return False
            continue
        u0, u1 = (lo[i] - a[i]) / d, (hi[i] - a[i]) / d
        if u0 > u1:
            u0, u1 = u1, u0
        t0, t1 = max(t0, u0), min(t1, u1)
        if t0 >= t1:
            return False
    return True


def clear_line(house, eye, target, ignore):
    """Nothing solid between his eyes and the last 0.35 m before the target (paul.luau rule)."""
    d = math.dist(eye, target)
    if d < 0.36:
        return True
    k = (d - 0.35) / d
    end = tuple(eye[i] + (target[i] - eye[i]) * k for i in range(3))
    for e, (lo, hi) in house.solids:
        if e is ignore or house.is_door(e) or "bed" in house.tags(e):
            continue
        if segment_hits(lo, hi, eye, end):
            return False
    return True


def reachable(house, e, target, reach):
    # Floors near the target's height: the storey it is on (anything up to 2.4 m below it).
    for r in [i * 0.1 for i in range(1, 13)]:
        n = max(8, int(2 * math.pi * r / 0.1))
        for k in range(n):
            a = 2 * math.pi * k / n
            x, z = target[0] + r * math.cos(a), target[2] + r * math.sin(a)
            fy = floor_under(house, x, z, target[1] + 0.3)
            if fy is None or target[1] - fy > 2.4:
                continue
            if not capsule_fits(house, x, fy, z, e):
                continue
            for eye_h in (EYE, 1.0):   # standing, or crouched for things low down
                eye = (x, fy + eye_h, z)
                if math.dist(eye, target) <= reach and clear_line(house, eye, target, e):
                    return True
    return False


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "game" / "scenes" / "house.vscene"
    house = House(path)
    errors, warnings = [], []

    for e in house.ents:
        tg = house.tags(e)
        if "interactable" not in tg or house.under_player(e):
            continue
        p = house.world[e["uuid"]][0]
        for o, box in house.solids:
            if o is e or o.get("parent") == e["uuid"] or e.get("parent") == o["uuid"]:
                continue
            if inside(p, box) and not house.is_door(o):
                errors.append(f"buried: {e['name']} at {tuple(round(v, 3) for v in p)} is inside {o['name']}")
        if house.is_door(e):
            continue
        reach = REACH_MARY if "mary" in tg else REACH
        if not reachable(house, e, p, reach):
            errors.append(f"unreachable: {e['name']} at {tuple(round(v, 3) for v in p)}")

    for flight in ("Stair Tread", "Cellar Tread"):
        tops = sorted(hi[1] for e, (lo, hi) in house.solids if e["name"].startswith(flight))
        rises = [b - a for a, b in zip(tops, tops[1:])]
        if rises and (max(rises) - min(rises) > 0.005 or max(rises) > 0.22):
            errors.append(f"stairs: {flight} rises {[round(r, 3) for r in rises]}")

    for e, (lo, hi) in house.solids:
        if "Joint" not in e["components"]:
            continue
        w = max(hi[0] - lo[0], hi[2] - lo[2])
        h = hi[1] - lo[1]
        if w < 0.70 or h < 1.95:
            errors.append(f"doors: {e['name']} leaf {w:.2f} x {h:.2f} m")

    # Anything hung or stood in a doorway: the phone that hung 10 cm into the kitchen door.
    HUNG = re.compile(r"Phone|Clock|Calendar|Picture|Photo|Mirror|Switch")   # "Wall Phone" is not a wall
    DOOR_PART = re.compile(r"Door|Frame|Casing|Jamb|Trim|Hinge|Knob|Threshold|Lintel|Header|Zone")

    def door_descendant(e):
        while e:
            if house.is_door(e):
                return True
            e = house.by_uuid.get(e.get("parent"))
        return False
    for d, (dlo, dhi) in house.solids:
        if "Joint" not in d["components"]:
            continue
        thin = 0 if dhi[0] - dlo[0] < dhi[2] - dlo[2] else 2
        vlo, vhi = list(dlo), list(dhi)
        vlo[thin] -= 0.25
        vhi[thin] += 0.25
        for e in house.ents:
            mr = e["components"].get("MeshRenderer")
            if not mr or mr.get("primitive") != "cube" or not mr.get("visible", True):
                continue
            if (STRUCTURE.search(e["name"]) and not HUNG.search(e["name"])) or DOOR_PART.search(e["name"]) \
                    or door_descendant(e):
                continue
            p, q, sc = house.world[e["uuid"]]
            if abs(q[0]) > 1e-3 or abs(q[1]) > 1e-3 or abs(q[2]) > 1e-3:
                continue
            lo = [p[k] - abs(sc[k]) / 2 for k in range(3)]
            hi = [p[k] + abs(sc[k]) / 2 for k in range(3)]
            pen = [min(hi[k], vhi[k]) - max(lo[k], vlo[k]) for k in range(3)]
            if min(pen) > 0.01:
                errors.append(f"doorway: {e['name']} stands in the opening of {d['name']}")

    furniture = [(e, b) for e, b in house.solids if not STRUCTURE.search(e["name"]) and not house.is_door(e)]
    for i, (a, (alo, ahi)) in enumerate(furniture):
        for b, (blo, bhi) in furniture[i + 1:]:
            pen = [min(ahi[k], bhi[k]) - max(alo[k], blo[k]) for k in range(3)]
            if min(pen) > 0.02:
                warnings.append(f"overlap: {a['name']} and {b['name']} by {tuple(round(v, 3) for v in pen)}")

    for w in warnings:
        print("warning:", w)
    for er in errors:
        print("error:", er)
    n_int = sum(1 for e in house.ents if "interactable" in house.tags(e))
    print(f"validated {path.name}: {len(house.ents)} entities, {len(house.solids)} solids, {n_int} interactables: "
          f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
