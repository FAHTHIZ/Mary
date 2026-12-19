"""Level Paul's Crouch_Idle: the stock kneel lifts one foot ~7 cm off the floor (asymmetric legs in the
generator). Copy the planted leg's rotation keys onto the other leg, mirrored across the sagittal plane
(the rig's rest frames mirror as (x, -y, -z, w)), so both boots sit on the floor.

    python3 tools/level_crouch.py [--from L|R] [glb]
Idempotent: rewrites the destination leg's sampler outputs in place."""
import json, struct, sys

LEG = ("UpperLeg", "LowerLeg", "Foot", "Toe")
CLIPS = ("Crouch_Idle",)


def level(path, src="R"):
    dst = "L" if src == "R" else "R"
    data = bytearray(open(path, "rb").read())
    jlen = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + jlen])
    bin_off = 20 + jlen + 8
    names = [n.get("name") for n in g["nodes"]]
    changed = 0
    for a in g["animations"]:
        if a["name"] not in CLIPS:
            continue
        out = {}
        for ch in a["channels"]:
            if ch["target"]["path"] == "rotation":
                out[names[ch["target"]["node"]]] = a["samplers"][ch["sampler"]]["output"]
        for b in LEG:
            s, d = g["accessors"][out[f"{b}.{src}"]], g["accessors"][out[f"{b}.{dst}"]]
            assert s["count"] == d["count"] and s["componentType"] == 5126
            def at(acc):
                bv = g["bufferViews"][acc["bufferView"]]
                return bin_off + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            so, do = at(s), at(d)
            for k in range(s["count"]):
                x, y, z, w = struct.unpack_from("<4f", data, so + 16 * k)
                struct.pack_into("<4f", data, do + 16 * k, x, -y, -z, w)
                changed += 1
    open(path, "wb").write(data)
    return changed


if __name__ == "__main__":
    args = sys.argv[1:]
    src = "R"
    if "--from" in args:
        i = args.index("--from"); src = args[i + 1]; del args[i:i + 2]
    p = args[0] if args else "game/assets/models/paul.glb"
    print(f"levelled {level(p, src)} keys from {src}")
