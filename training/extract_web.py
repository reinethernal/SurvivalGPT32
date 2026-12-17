from pathlib import Path

r = Path(__file__).resolve().parents[1]
p = (r / "firmware/SurvivalGPT32/web.h").read_text(encoding="utf-8")
start = "R\"SURVIVAL("
end = ")SURVIVAL\""
a = p.find(start) + len(start)
b = p.rfind(end)
html = p[a:b]
(r / "web/index.html").write_text(html, encoding="utf-8")
print("extracted", len(html), "bytes")
