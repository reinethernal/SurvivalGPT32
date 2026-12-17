from pathlib import Path

p = Path(__file__).with_name("index.html")
t = p.read_text(encoding="utf-8")
old = '<div id="adminmsg" aria-live="polite" class="muted"></div></section>'
new = '<div id="adminmsg" aria-live="polite" class="muted"></div></div></section>'
if old in t:
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print("closed adminwrap")
else:
    i = t.find('id="adminwrap"')
    j = t.find("</section>", i)
    print("near:", repr(t[j - 100 : j + 12]))
    if i >= 0 and t[j - 6 : j] != "</div>":
        p.write_text(t[:j] + "</div>" + t[j:], encoding="utf-8")
        print("inserted")
    else:
        print("ok or missing")
