"""Targeted retrieval smoke checks for v1.3 cards; not an independent quality benchmark."""
from pathlib import Path
import subprocess, tempfile, sys
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "tests"))
from utf8_arg import utf8_arg
cases = [
    ("как пользоваться компасом", "nav-compass"),
    ("остановка кровотечения давлением", "fa-bleed-press"),
    ("многослойная одежда", "cold-layers"),
    ("рации на маршруте", "rad-vhf"),
    ("план эвакуации из жилья", "fire-escape-plan"),
    ("запас на 72 часа", "prep-72h"),
    ("мытьё рук", "hygiene-hands"),  # alias card hyg-hands also OK topically
    ("хранение запаса воды", "wat-store"),
    ("генератор только снаружи", "en-generator-out"),
    ("правило 30-30", "wx-30-30"),
    ("непортящийся запас", "fd-stock"),
    ("следовать указаниям служб", "ev-order"),
    ("свисток сигнала", "tool-whistle"),
    ("темп на тропе", "for-pace"),
    ("осколки стекла", "urb-glass"),
    ("счёт пар шагов", "nv-pace-count"),
    ("давящая повязка", "fa-bandage"),
    ("обратный азимут", "nav-back"),
    ("пахнет газом в квартире", "city-gas"),
]
with tempfile.TemporaryDirectory() as td:
    exe = Path(td) / "extra"
    subprocess.run(
        ["g++", "-std=c++17", "-static", "-static-libgcc", "-static-libstdc++", "-O2", str(R / "tests/extra_cli.cpp"), "-o", str(exe)],
        check=True,
    )
    for q, want in cases:
        got = subprocess.check_output(
            [str(exe), "rag", str(R / "data/knowledge.skb"), utf8_arg(td, q)], text=True, encoding="utf-8"
        ).splitlines()[0].split("\t")[0]
        assert got == want, (q, got, want)
        print("PASS", q, got)
    print(f"{len(cases)}/{len(cases)} targeted top-1 retrieval checks; not a held-out benchmark.")
