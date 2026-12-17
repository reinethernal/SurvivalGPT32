"""Fetch Ready.gov (RU) hazard pages → procedural SKB cards.

- One H2-section → one or more cards.
- Steps are not capped at 3: use every list item / actionable sentence.
- If answer would exceed 4096 UTF-8 bytes, split into continuation cards
  (…-p2, …-p3) linked via related; step numbering continues across parts.

Public domain (FEMA/Ready.gov). Attribution in source URL.
Inspired by survival-llm library sources (SOURCES.md); we fetch pages, not the GB pack.
"""
from __future__ import annotations

import html as html_lib
import json
import re
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "_cache_ready"
CARDS = ROOT / "cards.json"
LIMIT_ANS = 4096
FOOT = (
    "Ограничение: справочная карточка по материалам Ready.gov (FEMA, public domain), "
    "не персональный план и не замена 112 / врача. Учитывайте местные указания служб."
)

UA = "SurvivalGPT32-KB/1.0 (offline companion; educational; +https://github.com/)"
BASE = "https://www.ready.gov"

# slug → (category, id_prefix, title_ru override or None, tags)
# Curated: procedural preparedness topics that map to our categories.
TOPICS: list[tuple[str, str, str, str | None, list[str]]] = [
    ("water", "Вода", "rdy-water", None, ["вода", "ready", "запас", "очистка"]),
    ("food", "Продукты", "rdy-food", None, ["еда", "ready", "запас", "холодильник"]),
    ("kit", "Подготовка", "rdy-kit", None, ["аптечка", "набор", "ready", "сумка"]),
    ("power-outages", "Энергия", "rdy-power", None, ["отключение", "свет", "генератор", "ready"]),
    ("home-fires", "Пожар", "rdy-fire", None, ["пожар", "дым", "эвакуация", "ready"]),
    ("floods", "Стихия", "rdy-flood", None, ["паводок", "наводнение", "ready"]),
    ("tornadoes", "Стихия", "rdy-tornado", None, ["смерч", "торнадо", "укрытие", "ready"]),
    ("hurricanes", "Стихия", "rdy-hurricane", None, ["ураган", "шторм", "ready"]),
    ("earthquakes", "Стихия", "rdy-quake", None, ["землетрясение", "тряска", "ready"]),
    ("winter-weather", "Холод", "rdy-winter", None, ["мороз", "снег", "лёд", "ready"]),
    ("heat", "Стихия", "rdy-heat", None, ["жара", "тепловой", "ready"]),
    ("thunderstorms-lightning", "Стихия", "rdy-storm", None, ["гроза", "молния", "ready"]),
    ("landslides-debris-flow", "Стихия", "rdy-landslide", None, ["оползень", "ready"]),
    ("tsunamis", "Стихия", "rdy-tsunami", None, ["цунами", "ready"]),
    ("volcanoes", "Стихия", "rdy-volcano", None, ["вулкан", "пепел", "ready"]),
    ("wildfires", "Пожар", "rdy-wildfire", None, ["лесной", "пожар", "дым", "ready"]),
    ("active-shooter", "Город", "rdy-shooter", None, ["стрельба", "укрытие", "ready"]),
    ("cybersecurity", "Подготовка", "rdy-cyber", "Кибербезопасность", ["кибер", "пароль", "ready"]),  # EN fallback
    ("evacuating-yourself-and-your-family", "Эвакуация", "rdy-evac", None, ["эвакуация", "сбор", "ready"]),
    ("shelter", "Эвакуация", "rdy-shelter", None, ["убежище", "укрытие", "ready"]),
    ("pets", "Подготовка", "rdy-pets", None, ["животные", "питомцы", "ready"]),
    ("financial-preparedness", "Подготовка", "rdy-finance", None, ["документы", "деньги", "ready"]),
    ("be-informed", "Связь", "rdy-alerts", None, ["оповещение", "радио", "ready"]),
    ("generators", "Энергия", "rdy-gen", None, ["генератор", "CO", "выхлоп", "ready"]),
    ("carbon-monoxide", "Город", "rdy-co", None, ["угарный", "CO", "ready"]),
    ("hazardous-materials-incidents", "Город", "rdy-hazmat", None, ["химия", "авария", "ready"]),
    ("nuclear-explosion", "Город", "rdy-nuclear", None, ["ядерный", "укрытие", "ready"]),
    ("pandemic", "Гигиена", "rdy-pandemic", None, ["пандемия", "заражение", "ready"]),
    ("explosions", "Город", "rdy-blast", None, ["взрыв", "ready"]),
]

SKIP_H2 = re.compile(
    r"related|связанн|share|подел|footer|подвал|translate|язык|resources?|ресурс|"
    r"download|скачать|video|видео|social|follow|подпис",
    re.I,
)
BOILER = re.compile(
    r"^(home|главная|skip|перейти|menu|меню|search|поиск|ready\.gov)\b",
    re.I,
)


def fetch(path: str) -> str:
    CACHE.mkdir(parents=True, exist_ok=True)
    safe = path.strip("/").replace("/", "_")
    dest = CACHE / f"{safe}.html"
    if dest.exists() and dest.stat().st_size > 2000:
        return dest.read_text(encoding="utf-8", errors="ignore")
    url = BASE + path
    r = subprocess.run(
        ["curl", "-sL", "-A", UA, "--max-time", "25", "--retry", "2", "-o", str(dest), "-w", "%{http_code}", url],
        capture_output=True,
        text=True,
    )
    code = (r.stdout or "").strip()
    if r.returncode != 0 or code not in {"200", "301", "302"} or not dest.exists() or dest.stat().st_size < 2000:
        if dest.exists():
            dest.unlink(missing_ok=True)
        raise RuntimeError(f"fetch failed {code or r.returncode} {url}")
    time.sleep(0.2)
    return dest.read_text(encoding="utf-8", errors="ignore")


def strip_tags(s: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</(p|div|li|h\d|tr)>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html_lib.unescape(s)
    s = s.replace("\xa0", " ")
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


def extract_main(html: str) -> str:
    m = re.search(r"<article\b[\s\S]*?</article>", html, re.I)
    if m:
        return m.group(0)
    m = re.search(r'<div[^>]+class="[^"]*region-content[^"]*"[\s\S]*?</div>\s*</div>', html, re.I)
    if m:
        return m.group(0)
    m = re.search(r"<main\b[\s\S]*?</main>", html, re.I)
    return m.group(0) if m else html


def page_title(html: str, fallback: str) -> str:
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)
    if m:
        t = strip_tags(m.group(1))
        if t and len(t) < 120:
            return t
    m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if m:
        t = strip_tags(m.group(1)).split("|")[0].split("–")[0].strip()
        if t:
            return t
    return fallback


def section_blocks(main_html: str) -> list[tuple[str, str]]:
    """Split article into (h2_title, inner_html) pairs; intro before first h2 as ('', html)."""
    parts = re.split(r"(<h2\b[^>]*>[\s\S]*?</h2>)", main_html, flags=re.I)
    out: list[tuple[str, str]] = []
    if parts and parts[0].strip():
        out.append(("", parts[0]))
    i = 1
    while i + 1 < len(parts):
        h = strip_tags(parts[i])
        body = parts[i + 1]
        out.append((h, body))
        i += 2
    return out


def list_items(chunk: str) -> list[str]:
    items = []
    for m in re.finditer(r"<li\b[^>]*>([\s\S]*?)</li>", chunk, re.I):
        t = strip_tags(m.group(1))
        t = re.sub(r"\s+", " ", t).strip(" •-\t")
        if 12 <= len(t) <= 420 and not BOILER.search(t):
            items.append(t)
    return items


def paragraph_steps(chunk: str) -> list[str]:
    """Fallback: split prose into short actionable sentences."""
    text = strip_tags(chunk)
    # drop nav crumbs
    lines = []
    for para in re.split(r"\n{2,}", text):
        para = re.sub(r"\s+", " ", para).strip()
        if len(para) < 40 or BOILER.search(para):
            continue
        if para.lower().startswith("http"):
            continue
        # split long paras on . ! ?
        bits = re.split(r"(?<=[.!?…])\s+(?=[A-ZА-ЯЁ«\"0-9])", para)
        for b in bits:
            b = b.strip()
            if 25 <= len(b) <= 380:
                lines.append(b)
    return lines


def steps_from_section(title: str, body: str) -> tuple[list[str], list[str], list[str]]:
    """Return (need, steps, avoid) — steps may be long; need/avoid from cues."""
    items = list_items(body)
    if len(items) < 2:
        items = paragraph_steps(body)
    need, steps, avoid = [], [], []
    for it in items:
        low = it.lower()
        if any(k in low for k in ("не ", "never ", "don't ", "do not ", "избега", "запрещ")):
            # Keep as step if it's instructional negation inside procedure; also copy to avoid if short
            steps.append(it)
            if len(it) < 160:
                avoid.append(it)
        elif any(k in low for k in ("подготов", "запаси", "имейте", "храните", "купите", "собери")) and len(steps) < 2:
            need.append(it)
            steps.append(it)
        else:
            steps.append(it)
    # Dedup preserve order
    def uniq(xs: list[str]) -> list[str]:
        seen, out = set(), []
        for x in xs:
            k = x[:80].lower()
            if k in seen:
                continue
            seen.add(k)
            out.append(x)
        return out

    steps = uniq(steps)
    need = uniq(need)[:8] or ["Официальные оповещения и местные указания служб", "Базовый набор: вода, связь, документы"]
    avoid = uniq(avoid)[:8]
    if not avoid:
        avoid = ["Не игнорируйте распоряжения местных властей и спасателей"]
    return need, steps, avoid


def pack_chunk(goal: str, need: list[str], steps: list[str], avoid: list[str], call: str, part: int, parts: int) -> str:
    head = f"Цель: {goal}"
    if parts > 1:
        head += f" (часть {part}/{parts})"
    body = [
        head,
        "",
        "Что подготовить:",
        *[f"— {x}" for x in need],
        "",
        "Пошагово:",
        *[f"{i}) {s}" for i, s in steps],
        "",
        "Не делать:",
        *[f"— {x}" for x in avoid],
        "",
        f"Когда звонить 112 / срочно к врачу: {call}",
        "",
        FOOT,
    ]
    return "\n".join(body).strip() + "\n"


def fit_parts(goal: str, need: list[str], steps: list[str], avoid: list[str], call: str) -> list[str]:
    """Emit 1..N answer texts; numbering of steps is continuous across parts."""
    numbered = list(enumerate(steps, 1))
    if not numbered:
        numbered = [(1, "Следуйте актуальным указаниям местных служб по этой теме.")]

    # Greedy pack: grow step list until next step would exceed LIMIT
    parts_steps: list[list[tuple[int, str]]] = []
    cur: list[tuple[int, str]] = []
    for item in numbered:
        trial = cur + [item]
        # provisional pack with unknown total parts
        text = pack_chunk(goal, need if not parts_steps else need[:3], trial, avoid[:4], call, 1, 1)
        if len(text.encode("utf-8")) <= LIMIT_ANS - 80 or not cur:
            cur = trial
        else:
            parts_steps.append(cur)
            cur = [item]
    if cur:
        parts_steps.append(cur)

    # If a single step itself is too big, hard-trim
    out = []
    n = len(parts_steps)
    for pi, chunk in enumerate(parts_steps, 1):
        text = pack_chunk(goal, need if pi == 1 else need[:3], chunk, avoid if pi == n else avoid[:3], call, pi, n)
        raw = text.encode("utf-8")
        if len(raw) > LIMIT_ANS:
            text = raw[: LIMIT_ANS - 8].decode("utf-8", "ignore").rstrip() + "\n"
        out.append(text)
    return out


def slugify(s: str) -> str:
    s = s.lower().replace("ё", "е")
    s = re.sub(r"[^a-z0-9а-я]+", "-", s, flags=re.I)
    s = re.sub(r"-+", "-", s).strip("-")
    # id must be [a-z0-9_-] only — transliterate roughly
    table = str.maketrans(
        {
            "а": "a",
            "б": "b",
            "в": "v",
            "г": "g",
            "д": "d",
            "е": "e",
            "ж": "zh",
            "з": "z",
            "и": "i",
            "й": "y",
            "к": "k",
            "л": "l",
            "м": "m",
            "н": "n",
            "о": "o",
            "п": "p",
            "р": "r",
            "с": "s",
            "т": "t",
            "у": "u",
            "ф": "f",
            "х": "h",
            "ц": "ts",
            "ч": "ch",
            "ш": "sh",
            "щ": "sch",
            "ъ": "",
            "ы": "y",
            "ь": "",
            "э": "e",
            "ю": "yu",
            "я": "ya",
        }
    )
    s = s.translate(table)
    s = re.sub(r"[^a-z0-9_-]+", "", s)
    return (s or "sec")[:28]


CALL_DEFAULT = "есть пострадавшие, угроза жизни, не можете эвакуироваться, сильное отравление/ожог/травма"


def _cyr_ratio(text: str) -> float:
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return 0.0
    cyr = sum(1 for ch in letters if "а" <= ch.lower() <= "я" or ch.lower() == "ё")
    return cyr / len(letters)


def _quality_ok(steps: list[str], answer: str) -> bool:
    joined = " ".join(steps)
    if len(steps) < 2:
        return False
    # Drop download/promo sheets
    dl = sum(1 for s in steps if re.search(r"\bdownload\b|скачать|information sheets|app store", s, re.I))
    if dl >= max(2, len(steps) // 3):
        return False
    # Prefer Russian Ready.gov pages; allow short EN only if mostly actionable and not sheet lists
    if _cyr_ratio(joined) < 0.25:
        if _cyr_ratio(answer) < 0.2 and len(steps) > 6:
            return False
        if re.search(r"Hazard Information Sheets|FEMA App", joined, re.I):
            return False
    return True


def cards_from_page(slug: str, cat: str, prefix: str, title_override: str | None, tags: list[str]) -> list[dict]:
    source = f"{BASE}/ru/{slug}"
    try:
        html = fetch(f"/ru/{slug}")
    except RuntimeError:
        html = fetch(f"/{slug}")
        source = f"{BASE}/{slug}"
    if "Page not found" in html or "не найден" in html.lower() or len(html) < 3000:
        html = fetch(f"/{slug}")
        source = f"{BASE}/{slug}"
    main = extract_main(html)
    page_t = title_override or page_title(html, slug.replace("-", " ").title())
    blocks = section_blocks(main)
    made: list[dict] = []
    for h2, body in blocks:
        if h2 and SKIP_H2.search(h2):
            continue
        need, steps, avoid = steps_from_section(h2, body)
        if len(steps) < 2 and not h2:
            continue
        if len(steps) < 2:
            continue
        goal = h2.strip() if h2 else page_t
        # Prefer concrete goal
        if h2:
            goal_full = f"{page_t}: {h2}" if page_t.lower() not in h2.lower() else h2
        else:
            goal_full = page_t
        # Probe quality on a single packed answer before splitting
        probe = pack_chunk(goal_full, need, list(enumerate(steps, 1)), avoid, CALL_DEFAULT, 1, 1)
        if not _quality_ok(steps, probe):
            continue
        answers = fit_parts(goal_full, need, steps, avoid, CALL_DEFAULT)
        base_id = f"{prefix}-{slugify(h2 or 'intro')}"
        ids = [base_id if i == 0 else f"{base_id}-p{i+1}" for i in range(len(answers))]
        for i, ans in enumerate(answers):
            cid = ids[i]
            title = goal_full if len(answers) == 1 else f"{goal_full} ({i+1}/{len(answers)})"
            if len(title) > 90:
                title = title[:87] + "…"
            # Titles from EN fallback: keep but mark
            if _cyr_ratio(title) < 0.2 and _cyr_ratio(ans) < 0.2:
                continue
            rel = []
            if i + 1 < len(ids):
                rel.append(ids[i + 1])
            if i > 0:
                rel.append(ids[0])
            made.append(
                {
                    "id": cid[:48],
                    "title": title,
                    "category": cat,
                    "tags": list(dict.fromkeys(tags + [slug, "ready-gov", f"steps{len(steps)}"])),
                    "related": rel,
                    "source": source,
                    "answer": ans,
                }
            )
    return made


def _fix_related(cards: list[dict]) -> None:
    ids = {c["id"] for c in cards}
    for c in cards:
        c["related"] = [r for r in c.get("related", []) if r in ids and r != c["id"]][:8]


def merge(new_cards: list[dict], budget_bytes: int = 80_000) -> tuple[list[dict], dict]:
    from build import build  # noqa: WPS433

    existing = json.loads(CARDS.read_text(encoding="utf-8"))
    kept = [c for c in existing if not str(c.get("id", "")).startswith("rdy-")]
    base_blob = build(kept)
    limit = min(820 * 1024, len(base_blob) + budget_bytes)

    used_ids = {c["id"] for c in kept}
    candidates: list[dict] = []
    for c in new_cards:
        c = dict(c)
        cid = c["id"]
        if cid in used_ids:
            n = 2
            while f"{cid[:40]}-{n}" in used_ids:
                n += 1
            cid = f"{cid[:40]}-{n}"[:48]
            c["id"] = cid
        used_ids.add(cid)
        candidates.append(c)

    # Binary search how many candidates fit (one rebuild per probe).
    lo, hi, best = 0, len(candidates), 0
    best_blob = base_blob
    while lo <= hi:
        mid = (lo + hi) // 2
        trial = kept + [dict(x) for x in candidates[:mid]]
        _fix_related(trial)
        try:
            blob = build(trial)
        except ValueError:
            hi = mid - 1
            continue
        if len(blob) <= limit:
            best, best_blob = mid, blob
            lo = mid + 1
        else:
            hi = mid - 1

    final = kept + [dict(x) for x in candidates[:best]]
    _fix_related(final)
    best_blob = build(final)
    CARDS.write_text(json.dumps(final, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return final, {"kept": len(kept), "added": best, "total": len(final), "skb": len(best_blob)}


def main() -> None:
    all_new: list[dict] = []
    errors = []
    for slug, cat, prefix, title_ov, tags in TOPICS:
        try:
            cards = cards_from_page(slug, cat, prefix, title_ov, tags)
            step_re = re.compile(r"^\d+\)", re.M)
            mx = max((len(step_re.findall(c["answer"])) for c in cards), default=0)
            print(f"ok {slug}: {len(cards)} cards, steps max {mx}", flush=True)
            all_new.extend(cards)
        except Exception as e:
            print(f"fail {slug}: {e}", flush=True)
            errors.append((slug, str(e)))
    # Prefer cards with more steps first (better density)
    all_new.sort(key=lambda c: -len(re.findall(r"^\d+\)", c["answer"], re.M)))
    final, stats = merge(all_new)
    print("STATS", stats, "errors", len(errors))
    if errors:
        for s, e in errors[:8]:
            print(" ", s, e)


if __name__ == "__main__":
    main()
