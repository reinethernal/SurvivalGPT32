"""Export cards.json → docs/KB-FULL.md (full offline knowledge dump)."""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = Path(__file__).resolve().parent / "cards.json"
OUT = ROOT / "docs" / "KB-FULL.md"


def main() -> None:
    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    rdy = [c for c in cards if str(c["id"]).startswith("rdy-")]
    cats = Counter(c["category"] for c in cards)
    step_re = re.compile(r"^\d+\)", re.M)

    lines: list[str] = []
    lines.append("# SurvivalGPT-32 — полная база знаний")
    lines.append("")
    lines.append(f"Дата выгрузки: {date.today().isoformat()}")
    lines.append(f"Всего карточек: **{len(cards)}**")
    lines.append(f"Из Ready.gov (`rdy-*`): **{len(rdy)}**")
    lines.append("")
    lines.append("## Категории")
    lines.append("")
    for cat, n in sorted(cats.items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"- {cat}: {n}")
    lines.append("")
    lines.append("## Карточки Ready.gov (импорт)")
    lines.append("")
    lines.append("| id | категория | шагов | название |")
    lines.append("|---|---|---:|---|")
    for c in sorted(rdy, key=lambda z: (z["category"], z["id"])):
        n = len(step_re.findall(c["answer"]))
        title = c["title"].replace("|", "\\|")
        lines.append(f"| `{c['id']}` | {c['category']} | {n} | {title} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Все карточки")
    lines.append("")

    by_cat: dict[str, list] = {}
    for c in cards:
        by_cat.setdefault(c["category"], []).append(c)

    for cat in sorted(by_cat):
        lines.append(f"## {cat}")
        lines.append("")
        for c in sorted(by_cat[cat], key=lambda z: z["id"]):
            tags = c["tags"] if isinstance(c["tags"], list) else str(c["tags"]).split()
            rel = c["related"] if isinstance(c["related"], list) else []
            n = len(step_re.findall(c["answer"]))
            lines.append(f"### `{c['id']}` — {c['title']}")
            lines.append("")
            lines.append(f"- Категория: {c['category']}")
            lines.append(f"- Шагов (нумерованных): {n}")
            lines.append(f"- Теги: {', '.join(tags)}")
            if rel:
                lines.append(f"- Связанные: {', '.join(f'`{r}`' for r in rel)}")
            lines.append(f"- Источник: {c['source']}")
            lines.append("")
            lines.append("```")
            lines.append(c["answer"].rstrip())
            lines.append("```")
            lines.append("")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes), cards={len(cards)}, rdy={len(rdy)}")


if __name__ == "__main__":
    main()
