"""Write story/DIALOGUE.md from game/data/dialogue.json (the JSON is the source of truth)."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
d = json.load(open(os.path.join(ROOT, "game", "data", "dialogue.json")))
names = {"paul": "Paul", "mary": "Mary", "tess": "Tess", "earl": "Earl (crosstalk)",
         "sweetheart": "The Sweetheart", "kayla": "Kayla (borrowed)", "young_mary": "Young Mary, 1943",
         "developer": "The developer (VOID)"}
out = ["# MARY: Dialogue Script", "",
       "Generated from `game/data/dialogue.json` by `tools/voice/dialogue_md.py`. Edit the JSON, not this file.", "",
       d["_format"], "", "## Speakers", ""]
for k, v in d["speakers"].items():
    out.append(f"- **{names[k]}:** {v}")
cur = None
for l in d["lines"]:
    if l["speaker"] != cur:
        cur = l["speaker"]
        out += ["", f"## {names[cur]}", ""]
    if "variants" in l:
        out.append(f"**`{l['id']}`**: {l['when']}")
        out.append("")
        out.append("| Nerve | Line |")
        out.append("|---|---|")
        for k, v in l["variants"].items():
            out.append(f"| {k} | {v} |")
        out.append("")
    else:
        extra = f" ({l['intonation']})" if l.get("intonation") else ""
        out.append(f"- **`{l['id']}`**{extra}: {l['when']}. *{l['text']}*" if False else
                   f"- **`{l['id']}`**{extra}, {l['when']}: \"{l['text']}\"")
open(os.path.join(ROOT, "story", "DIALOGUE.md"), "w").write("\n".join(out) + "\n")
print("ok")
