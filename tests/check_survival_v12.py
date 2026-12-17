"""Targeted retrieval smoke checks; not an independent quality benchmark."""
from pathlib import Path
import subprocess, tempfile, sys
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "tests"))
from utf8_arg import utf8_arg
cases = [
    ("как пользоваться компасом", "nav-compass"),
    ("магнитное склонение", "nav-declination"),
    ("обратный азимут", "nav-back"),
    ("как читать топографическую карту", "nav-topo"),
    ("заблудился в лесу", "nav-lost"),
    ("ночёвка при потере пути", "forest-night"),
    ("как подать сигнал спасателям", "forest-rescue"),
    ("как снять клеща", "forest-tick-bite"),
    ("как потушить костер", "forest-fire"),
    ("лесной пожар", "forest-wildfire"),
    ("как перейти реку", "forest-river"),
    ("пахнет газом в квартире", "city-gas"),
    ("пожар в многоквартирном доме", "city-fire"),
    ("город без интернета", "city-route"),
    ("химическая авария", "city-chemical"),
    ("затопило подвал", "city-flood"),
    ("нет отопления", "city-winter"),
    ("сотовая сеть перегружена", "city-contacts"),
    ("эвакуация из города", "city-evac"),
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
