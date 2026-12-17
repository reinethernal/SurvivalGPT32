"""Parse docs/KB-FULL-expanded.md (or KB-FULL.md) → knowledge/cards.json + SKB."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "knowledge"))
from build import LIMIT, build  # noqa: E402

CARD_RE = re.compile(
    r"^### `([^`]+)` — (.+)\n"
    r"\n"
    r"(?:- Категория: (.+)\n)?"
    r"(?:- Шагов \(нумерованных\): .+\n)?"
    r"(?:- Теги: (.+)\n)?"
    r"(?:- Связанные: (.+)\n)?"
    r"(?:- Источник: (.+)\n)?"
    r"\n"
    r"```\n([\s\S]*?)\n```",
    re.M,
)
ID_RE = re.compile(r"^[a-z0-9_-]{1,48}$")
CAT_HEADER = re.compile(r"^## (.+)$", re.M)


def parse_related(raw: str | None) -> list[str]:
    if not raw:
        return []
    return re.findall(r"`([^`]+)`", raw)


def parse_tags(raw: str | None) -> list[str]:
    if not raw:
        return []
    out = []
    for t in raw.split(","):
        t = t.strip()
        if t:
            out.append(t.replace(" ", "-")[:48])
    # tags must be space-joined in meta without newlines; keep readable tokens
    clean = []
    for t in out:
        t = re.sub(r"\s+", "-", t)
        t = re.sub(r"[^\w\-а-яёА-ЯЁ]+", "", t, flags=re.I)
        if t:
            clean.append(t[:40])
    return list(dict.fromkeys(clean))[:24] or ["kb"]


def ensure_id(cid: str, used: set[str]) -> str:
    cid = cid.strip().lower()
    cid = re.sub(r"[^a-z0-9_-]+", "-", cid)
    cid = re.sub(r"-+", "-", cid).strip("-")[:48] or "card"
    if not ID_RE.fullmatch(cid):
        cid = re.sub(r"[^a-z0-9_-]", "", cid)[:48] or "card"
    base = cid
    n = 2
    while cid in used:
        suf = f"-{n}"
        cid = (base[: 48 - len(suf)] + suf)[:48]
        n += 1
    used.add(cid)
    return cid


def parse_md(text: str) -> list[dict]:
    # Track current ## category for cards missing explicit category line
    cat_spans: list[tuple[int, str]] = []
    for m in CAT_HEADER.finditer(text):
        name = m.group(1).strip()
        if name in {"Категории", "Расширение ext-*", "Карточки Ready.gov (импорт)", "Все карточки"}:
            continue
        if name.startswith("SurvivalGPT"):
            continue
        cat_spans.append((m.start(), name))

    def cat_at(pos: int) -> str:
        cur = "Подготовка"
        for start, name in cat_spans:
            if start <= pos:
                cur = name
            else:
                break
        return cur

    cards = []
    used: set[str] = set()
    for m in CARD_RE.finditer(text):
        cid, title, cat, tags_s, rel_s, source, answer = m.groups()
        cat = (cat or cat_at(m.start())).strip()
        source = (source or "https://www.ready.gov/").strip()
        if not source.startswith("https://"):
            source = "https://www.ready.gov/"
        answer = answer.strip() + "\n"
        # Each SKB answer is LZ'd alone — shared footers do not compress across cards.
        answer = re.sub(r"\nОграничение:[\s\S]*$", "\n", answer, count=1)
        answer = re.sub(r"^Цель:[^\n]*\n+", "", answer)
        answer = answer.replace("Что подготовить:", "Нужно:")
        answer = answer.replace("Пошагово:", "Шаги:")
        answer = answer.replace("Не делать:", "Не:")
        answer = re.sub(
            r"Когда звонить 112 / срочно к врачу:\s*",
            "112: ",
            answer,
        )
        answer = re.sub(r"^— ", "- ", answer, flags=re.M)
        # Drop diagram blocks if present (optional visuals; save flash)
        answer = re.sub(r"\n?:::svg\r?\n[\s\S]*?\r?\n:::", "", answer)
        answer = re.sub(r"\n?:::ascii\r?\n[\s\S]*?\r?\n:::", "", answer)
        answer = re.sub(r"\nСхема:\n?", "\n", answer)
        answer = re.sub(r"\n{3,}", "\n\n", answer).strip() + "\n"
        raw = answer.encode("utf-8")
        if len(raw) > 4096:
            answer = raw[:4080].decode("utf-8", "ignore").rstrip() + "\n"
        if not answer.strip():
            continue
        title = title.strip()
        if len(title.encode("utf-8")) > 200:
            title = title[:120].rstrip() + "…"
        # metadata cannot contain newlines
        title = title.replace("\n", " ").replace("\r", "")
        cat = cat.replace("\n", " ").replace("\r", "")
        cid = ensure_id(cid, used)
        tags = parse_tags(tags_s)
        # Prefer ascii-ish tags for search; keep Cyrillic as-is if present (build allows UTF-8)
        cards.append(
            {
                "id": cid,
                "title": title,
                "category": cat[:90],
                "tags": tags,
                "related": parse_related(rel_s),
                "source": source,
                "answer": answer,
            }
        )
    return cards


def fix_related(cards: list[dict]) -> None:
    ids = {c["id"] for c in cards}
    for c in cards:
        c["related"] = [r for r in c.get("related", []) if r in ids and r != c["id"]][:8]


def fit_limit(cards: list[dict]) -> tuple[list[dict], bytes]:
    fix_related(cards)
    try:
        blob = build(cards)
        return cards, blob
    except ValueError as e:
        if "file too large" not in str(e) and "too large" not in str(e):
            raise

    # Drop lowest-priority: prefer keeping non-ext first? Keep all core, trim ext-* from end by size
    core = [c for c in cards if not c["id"].startswith("ext-")]
    ext = [c for c in cards if c["id"].startswith("ext-")]
    # binary search how many ext fit
    lo, hi, best = 0, len(ext), -1
    best_cards = None
    best_blob = None
    while lo <= hi:
        mid = (lo + hi) // 2
        trial = core + ext[:mid]
        fix_related(trial)
        try:
            blob = build(trial)
        except ValueError:
            hi = mid - 1
            continue
        if len(blob) <= LIMIT:
            best, best_cards, best_blob = mid, trial, blob
            lo = mid + 1
        else:
            hi = mid - 1
    if best_cards is None:
        # even core too big — drop from end of core
        lo, hi = 40, len(core)
        while lo <= hi:
            mid = (lo + hi) // 2
            trial = core[:mid]
            fix_related(trial)
            try:
                blob = build(trial)
            except ValueError:
                hi = mid - 1
                continue
            if len(blob) <= LIMIT:
                best_cards, best_blob = trial, blob
                lo = mid + 1
            else:
                hi = mid - 1
        if best_cards is None:
            raise SystemExit("cannot fit any SKB under limit")
        print(f"trimmed core to {len(best_cards)} cards")
        return best_cards, best_blob
    print(f"kept all {len(core)} core + {best}/{len(ext)} ext-*")
    return best_cards, best_blob


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "md",
        nargs="?",
        type=Path,
        default=ROOT / "docs" / "KB-FULL-expanded.md",
    )
    args = ap.parse_args()
    text = args.md.read_text(encoding="utf-8")
    cards = parse_md(text)
    print(f"parsed {len(cards)} cards from {args.md.name}")
    if len(cards) < 10:
        raise SystemExit("parse produced too few cards")
    if len({c["category"] for c in cards}) > 32:
        raise SystemExit("too many categories")

    cards, blob = fit_limit(cards)
    out_json = ROOT / "knowledge" / "cards.json"
    out_json.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    skb = ROOT / "data" / "knowledge.skb"
    skb.parent.mkdir(parents=True, exist_ok=True)
    skb.write_bytes(blob)
    print(f"wrote {out_json} ({len(cards)} cards)")
    print(f"wrote {skb} ({len(blob)} bytes / limit {LIMIT})")


if __name__ == "__main__":
    main()
