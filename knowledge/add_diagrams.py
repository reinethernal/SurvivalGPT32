"""Inject ASCII + tiny SVG diagrams into key instruction cards (:::ascii / :::svg)."""
from __future__ import annotations

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
MAX_ANS = 4096

# Insert after first blank line following Цель:, else before Пошагово:, else at end.
INSERT_RE = re.compile(r"(Цель:[^\n]*\n)(\n)?", re.M)
BEFORE_STEPS = re.compile(r"\nПошагово:")


def block(ascii_art: str, svg: str) -> str:
    return (
        "\nСхема:\n"
        f":::ascii\n{ascii_art.rstrip()}\n:::\n"
        f":::svg\n{svg.strip()}\n:::\n"
    )


DIAGRAMS: dict[str, tuple[str, str]] = {
    "fire": (
        "  [дым↑↑↑↑↑↑↑↑]\n"
        "  вы → низко → выход\n"
        "  =====пол=====",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 72">'
        '<rect x="0" y="0" width="160" height="26" fill="#4a5560"/>'
        '<text x="80" y="17" text-anchor="middle" fill="#c8d0d8" font-size="11">дым</text>'
        '<path d="M18 58h36M28 58v-10M46 58v-10M32 48h10" stroke="#b7df88" fill="none" stroke-width="2"/>'
        '<text x="100" y="56" fill="#edf2e9" font-size="11">низко → выход</text></svg>',
    ),
    "fire-crawl": (
        "  [====дым====]\n"
        "     ○─○─→ выход\n"
        "  =====пол=====",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 72">'
        '<rect x="0" y="0" width="160" height="24" fill="#4a5560"/>'
        '<text x="80" y="16" text-anchor="middle" fill="#c8d0d8" font-size="10">дым сверху</text>'
        '<circle cx="36" cy="52" r="5" fill="#b7df88"/>'
        '<path d="M42 52h40" stroke="#b7df88" stroke-width="2"/>'
        '<text x="110" y="56" fill="#edf2e9" font-size="11">выход</text></svg>',
    ),
    "fire-stop-drop": (
        "  1 СТОП   2 УПАДИ   3 КАТАЙСЯ\n"
        "    |         ○           ≈≈≈\n"
        "    ○        /|\\         ≈≈≈",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 70">'
        '<text x="30" y="16" text-anchor="middle" fill="#edf2e9" font-size="10">СТОП</text>'
        '<circle cx="30" cy="42" r="8" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '<text x="90" y="16" text-anchor="middle" fill="#edf2e9" font-size="10">УПАДИ</text>'
        '<rect x="74" y="34" width="32" height="14" rx="3" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '<text x="150" y="16" text-anchor="middle" fill="#edf2e9" font-size="10">КАТАЙСЯ</text>'
        '<path d="M130 48c8-10 20-10 28 0" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '</svg>',
    ),
    "fire-extinguisher": (
        "  PASS:  P чека → A на цель → S жми → S мети\n"
        "         [огнетушитель] ----→  *огонь*\n"
        "         спиной к ВЫХОДУ",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 70">'
        '<rect x="10" y="20" width="22" height="36" rx="3" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '<path d="M32 28h28" stroke="#b7df88" stroke-width="2"/>'
        '<text x="80" y="34" fill="#edf2e9" font-size="10">PASS</text>'
        '<circle cx="140" cy="40" r="14" fill="none" stroke="#e8ba72" stroke-width="2"/>'
        '<text x="140" y="44" text-anchor="middle" fill="#e8ba72" font-size="9">огонь</text></svg>',
    ),
    "fire-escape-plan": (
        "  комната A --дверь--> коридор --> выход1\n"
        "      |                              ^\n"
        "   окно/запас ------------------- выход2\n"
        "              встреча снаружи ★",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 80">'
        '<rect x="8" y="20" width="40" height="28" fill="none" stroke="#b7df88"/>'
        '<text x="28" y="38" text-anchor="middle" fill="#edf2e9" font-size="9">комн</text>'
        '<path d="M48 34h40" stroke="#b7df88" stroke-width="2" marker-end="url(#a)"/>'
        '<rect x="90" y="20" width="36" height="28" fill="none" stroke="#b7df88"/>'
        '<text x="108" y="38" text-anchor="middle" fill="#edf2e9" font-size="9">выход</text>'
        '<circle cx="150" cy="60" r="8" fill="#b7df88"/>'
        '<text x="150" y="78" text-anchor="middle" fill="#edf2e9" font-size="9">встреча</text></svg>',
    ),
    "water": (
        "  источник → осветлить → кипятить 1–3 мин → тара\n"
        "     ○           ░░░           ≋≋≋            [ ]",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 60">'
        '<circle cx="20" cy="30" r="10" fill="none" stroke="#7eb8e8" stroke-width="2"/>'
        '<path d="M34 30h28" stroke="#aab9ae" stroke-width="2"/>'
        '<rect x="66" y="18" width="28" height="24" fill="none" stroke="#aab9ae"/>'
        '<path d="M98 30h28" stroke="#aab9ae" stroke-width="2"/>'
        '<path d="M130 22c4 4 4 12 0 16M142 22c4 4 4 12 0 16" fill="none" stroke="#e8ba72" stroke-width="2"/>'
        '<path d="M150 30h18" stroke="#aab9ae" stroke-width="2"/>'
        '<rect x="172" y="18" width="20" height="24" fill="none" stroke="#b7df88"/></svg>',
    ),
    "water-boil": (
        "      крышка\n"
        "    ┌────────┐\n"
        "    │  ≋≋≋≋  │  ← кипение 1 мин (≥2000 м: 3)\n"
        "    └────────┘\n"
        "       огонь",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 80">'
        '<rect x="40" y="18" width="60" height="36" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '<path d="M50 32c4 3 8 3 12 0M70 32c4 3 8 3 12 0" fill="none" stroke="#7eb8e8" stroke-width="2"/>'
        '<path d="M55 62c5-8 25-8 30 0" fill="none" stroke="#e8ba72" stroke-width="2"/>'
        '<text x="70" y="14" text-anchor="middle" fill="#edf2e9" font-size="10">кипяток</text></svg>',
    ),
    "water-filter": (
        "  грязная → [фильтр] → чистая (+кипяток/химия при вирусах)\n"
        "     ≈≈≈        ║          ○",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 60">'
        '<circle cx="24" cy="30" r="12" fill="none" stroke="#aab9ae"/>'
        '<path d="M40 30h28" stroke="#aab9ae" stroke-width="2"/>'
        '<rect x="70" y="14" width="36" height="32" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '<text x="88" y="34" text-anchor="middle" fill="#edf2e9" font-size="9">фильтр</text>'
        '<path d="M110 30h28" stroke="#aab9ae" stroke-width="2"/>'
        '<circle cx="154" cy="30" r="12" fill="none" stroke="#7eb8e8" stroke-width="2"/></svg>',
    ),
    "fa-bleed-press": (
        "  рана ★  ← прямое давление (марля/ткань)\n"
        "    рука/нога\n"
        "  ==============  не снимать промокшее — добавить слой",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 70">'
        '<path d="M20 40h90" stroke="#edf2e9" stroke-width="3"/>'
        '<circle cx="70" cy="40" r="8" fill="#c45c5c"/>'
        '<path d="M70 18v14" stroke="#b7df88" stroke-width="3"/>'
        '<text x="100" y="22" fill="#edf2e9" font-size="10">давление</text></svg>',
    ),
    "fa-tourniquet": (
        "  жгут высоко над раной (ближе к туловищу)\n"
        "  туловище |====ЖГУТ====| --- ★ рана --- кисть/стопа\n"
        "  время установки записать; 112",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 190 60">'
        '<path d="M10 30h160" stroke="#edf2e9" stroke-width="3"/>'
        '<rect x="50" y="20" width="28" height="20" fill="#b7df88"/>'
        '<text x="64" y="34" text-anchor="middle" fill="#152414" font-size="9">жгут</text>'
        '<circle cx="130" cy="30" r="7" fill="#c45c5c"/>'
        '<text x="130" y="52" text-anchor="middle" fill="#edf2e9" font-size="9">рана</text></svg>',
    ),
    "nav-compass": (
        "        N\n"
        "        |\n"
        "   W —— + —— E\n"
        "        |\n"
        "        S     красный конец → север",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">'
        '<circle cx="60" cy="60" r="40" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '<path d="M60 28v64M28 60h64" stroke="#35483b" stroke-width="1"/>'
        '<path d="M60 60l0-28" stroke="#c45c5c" stroke-width="3"/>'
        '<text x="60" y="20" text-anchor="middle" fill="#edf2e9" font-size="12">N</text>'
        '<text x="60" y="112" text-anchor="middle" fill="#edf2e9" font-size="12">S</text>'
        '<text x="14" y="64" fill="#edf2e9" font-size="12">W</text>'
        '<text x="100" y="64" fill="#edf2e9" font-size="12">E</text></svg>',
    ),
    "forest-shelter": (
        "      /|\\  конёк\n"
        "     / | \\ навес от ветра\n"
        "    /  |  \\\n"
        "   =========  земля выше луж",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 80">'
        '<path d="M20 60 L70 18 L120 60 Z" fill="none" stroke="#b7df88" stroke-width="2"/>'
        '<path d="M70 18v42" stroke="#aab9ae" stroke-width="2"/>'
        '<line x1="15" y1="62" x2="125" y2="62" stroke="#35483b" stroke-width="2"/>'
        '<text x="70" y="76" text-anchor="middle" fill="#edf2e9" font-size="10">укрытие</text></svg>',
    ),
}


def inject(answer: str, payload: str) -> str | None:
    if ":::svg" in answer or ":::ascii" in answer:
        return None  # already has diagrams
    m = INSERT_RE.search(answer)
    if m:
        at = m.end()
        cand = answer[:at] + payload + answer[at:]
    else:
        m2 = BEFORE_STEPS.search(answer)
        if m2:
            at = m2.start()
            cand = answer[:at] + "\n" + payload + answer[at:]
        else:
            cand = answer.rstrip() + "\n" + payload
    if len(cand.encode("utf-8")) > MAX_ANS:
        return None
    return cand


def main() -> None:
    path = ROOT / "cards.json"
    cards = json.loads(path.read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in cards}
    ok = skip = fail = 0
    for cid, (ascii_art, svg) in DIAGRAMS.items():
        c = by_id.get(cid)
        if not c:
            print("missing", cid)
            fail += 1
            continue
        payload = block(ascii_art, svg)
        new = inject(c["answer"], payload)
        if new is None:
            if ":::svg" in c["answer"]:
                print("skip (exists)", cid)
                skip += 1
            else:
                print("fail (size)", cid, len(c["answer"].encode()), "+", len(payload.encode()))
                fail += 1
            continue
        c["answer"] = new
        print("ok", cid, len(new.encode()))
        ok += 1
    path.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"done: ok={ok} skip={skip} fail={fail}")


if __name__ == "__main__":
    main()
