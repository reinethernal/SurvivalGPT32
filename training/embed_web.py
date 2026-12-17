from pathlib import Path
r=Path(__file__).resolve().parents[1]
p=(r/'web/index.html').read_text(encoding='utf-8')
assert ')SURVIVAL"' not in p
(r/'firmware/SurvivalGPT32/web.h').write_text('#pragma once\n#include <Arduino.h>\nstatic const char PAGE[] PROGMEM = R"SURVIVAL('+p+')SURVIVAL";\n',encoding='utf-8')
