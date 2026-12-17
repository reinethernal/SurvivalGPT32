from pathlib import Path
import subprocess, tempfile, math, sys
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "tests"))
from utf8_arg import utf8_arg
with tempfile.TemporaryDirectory() as d:
    exe = Path(d) / "extra"
    subprocess.run(
        ["g++", "-std=c++17", "-static", "-static-libgcc", "-static-libstdc++", "-O2", str(R / "tests/extra_cli.cpp"), "-o", str(exe)],
        check=True,
    )
    def run(*a):
        return subprocess.run([str(exe), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
    tests = [
        ("power", 12, 2, 0, 24),
        ("current", 24, 12, 0, 2),
        ("resistance", 12, 2, 0, 6),
        ("runtime", 100, 20, 80, 4),
        ("energy", 60, 2, 0, 120),
        ("distance", 5, 4, 0, 20),
        ("water", 3, 2, 4, 24),
        ("fuel", 150, 8, 0, 12),
        ("solar", 100, 4, 80, 320),
        ("pace", 5, 40, 0, 8),
        ("back_azimuth", 70, 0, 0, 250),
        ("pack_weight", 10, 2, 1.5, 13.5),
        ("radio_horizon", 4, 1, 0, 3.57 * (4**0.5 + 1**0.5)),
        ("water_group", 4, 6, 0.5, 12),
    ]
    for t, a, b, c, x in tests:
        p = run("calc", t, a, b, c)
        assert p.returncode == 0 and math.isclose(float(p.stdout), x, rel_tol=1e-9, abs_tol=1e-9), p
    for t, a, b, c in [("current", 2, 0, 0), ("power", -1, 2, 0), ("solar", 100, 4, 101), ("foo", 0, 0, 0)]:
        assert run("calc", t, a, b, c).returncode == 3
    print("14 calculations + 4 invalid inputs passed")
    model = R / "models/default.smd"
    assert run("model", model).returncode == 0
    bad = Path(d) / "bad.smd"
    b = bytearray(model.read_bytes())
    b[-1] ^= 1
    bad.write_bytes(b)
    assert run("model", bad).returncode == 3
    print("Model package CRC: valid and corrupt cases passed")
    for q in ["кипячение воды", "угарный газ генератор", "гроза молния", "холодильник без электричества", "квантовая хромодинамика"]:
        p = run("rag", R / "data/knowledge.skb", utf8_arg(d, q))
        assert p.returncode == 0
        print(q, repr(p.stdout.strip()))
        assert bool(p.stdout.strip()) == (q != "квантовая хромодинамика")
    print("5 RAG smoke cases passed (not retrieval-quality benchmark)")
