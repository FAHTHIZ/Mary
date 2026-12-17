"""Parse the dialogue markup used in game/data/dialogue.json into render segments.

Segments are tuples:
  ("speech", text, whisper: bool, cut: bool)   cut=True means the word is broken off mid-way
  ("breath", kind)                              kind in {"breath", "shaky", "exhale"}
  ("pause", ms)
"""
import re

TOKEN = re.compile(r"\[(breath|shaky|exhale)\]|\[pause (\d+)\]|\[whisper\]|\[/whisper\]")


def parse(text):
    segs = []
    whisper = False
    pos = 0
    for m in TOKEN.finditer(text):
        _speech(text[pos:m.start()], whisper, segs)
        tok = m.group(0)
        if m.group(1):
            segs.append(("breath", m.group(1)))
        elif m.group(2):
            segs.append(("pause", int(m.group(2))))
        elif tok == "[whisper]":
            whisper = True
        elif tok == "[/whisper]":
            whisper = False
        pos = m.end()
    _speech(text[pos:], whisper, segs)
    return segs


def _speech(chunk, whisper, segs):
    chunk = chunk.strip()
    if not chunk:
        return
    # "I'm-- I'm up" -> a broken-off "I'm", a short gap, then "I'm up".
    parts = [p.strip() for p in chunk.split("--")]
    for i, p in enumerate(parts):
        if not p:
            continue
        cut = i < len(parts) - 1
        segs.append(("speech", p, whisper, cut))
        if cut:
            segs.append(("pause", 140))


if __name__ == "__main__":
    for s in parse("[shaky] It's-- it's me, Mom. [pause 300] [whisper]It's Palko.[/whisper]"):
        print(s)
