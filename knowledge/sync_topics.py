"""Sync firmware/topics.h with short fallback answers (full text lives in SKB)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cards = {c["id"]: c for c in json.loads((ROOT / "knowledge/cards.json").read_text(encoding="utf-8"))}
ids = ["water", "kit", "power", "firstaid", "fire", "flood", "food", "comms", "cold"]


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "")


def short_answer(text: str, limit: int = 420) -> str:
    lines = [ln for ln in text.split("\n") if ln.strip()]
    # Prefer goal + first few steps
    out = []
    for ln in lines:
        out.append(ln)
        if len("\n".join(out).encode()) >= limit:
            break
    s = "\n".join(out).strip()
    if "112" not in s:
        s += " При угрозе жизни — 112."
    return s


lines = [
    "#pragma once",
    "struct Topic { const char* id; const char* title; const char* answer; const char* source; };",
    "static constexpr Topic topics[] = {",
]
for i in ids:
    c = cards[i]
    lines.append(
        '{"%s","%s","%s","%s"},'
        % (c["id"], esc(c["title"]), esc(short_answer(c["answer"])), esc(c["source"]))
    )
lines.append(
    '{"unknown","Неизвестный запрос","В базе нет надёжного ответа на этот вопрос. Уточните запрос или откройте справочник по категориям. Не полагайтесь на устройство при угрозе жизни.",""}'
)
lines.append("};")
out = ROOT / "firmware/SurvivalGPT32/topics.h"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote", out, "bytes", out.stat().st_size)
