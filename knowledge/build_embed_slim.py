"""Build full LittleFS SKB + slim PROGMEM fallback (fit app partition)."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "knowledge"))
from build import build  # noqa: E402

LIMIT_SLIM = 220 * 1024  # keep PROGMEM fallback modest
_DIAG_RE = re.compile(r":::svg\r?\n[\s\S]*?\r?\n:::|:::ascii\r?\n[\s\S]*?\r?\n:::")

cards = json.loads((ROOT / "knowledge/cards.json").read_text(encoding="utf-8"))

full = build(cards)
(ROOT / "data/knowledge.skb").write_bytes(full)
print(f"littlefs skb: {len(full)} bytes, {len(cards)} cards")


slim = []
for c in cards:
    # Drop diagram blocks in PROGMEM slim so truncated answers stay readable text.
    ans = _DIAG_RE.sub("", c["answer"])
    ans = re.sub(r"\nСхема:\n?", "\n", ans)
    lines = [ln for ln in ans.split("\n") if ln.strip()]
    keep = []
    for ln in lines:
        keep.append(ln)
        if len("\n".join(keep).encode()) >= 360:
            break
    text = "\n".join(keep).strip()
    if not text.endswith("112") and "112" not in text:
        text += "\nПри угрозе жизни — 112."
    raw = text.encode()
    if len(raw) > 4096:
        text = raw[:4080].decode("utf-8", "ignore")
    slim.append({**c, "answer": text})

blob = build(slim)
# Drop cards from the end until under LIMIT_SLIM if needed
while len(blob) > LIMIT_SLIM and len(slim) > 40:
    slim = slim[:-10]
    # fix related
    ids = {c["id"] for c in slim}
    for c in slim:
        c["related"] = [r for r in c["related"] if r in ids][:6]
    blob = build(slim)

h = ROOT / "firmware/SurvivalGPT32/knowledge_builtin.h"
h.write_text(
    "#pragma once\n#include <stdint.h>\nstatic const uint8_t KB_BUILTIN[] = {\n"
    + ",\n".join(",".join(str(x) for x in blob[i : i + 24]) for i in range(0, len(blob), 24))
    + "\n};\n",
    encoding="utf-8",
)
print(f"builtin slim: {len(slim)} cards, {len(blob)} bytes, header {h.stat().st_size}")
