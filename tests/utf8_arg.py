"""Write a UTF-8 temp file and return @path for MinGW argv-safe CLI args."""
from pathlib import Path
_seq = 0
def utf8_arg(td, text: str) -> str:
    global _seq
    _seq += 1
    p = Path(td) / f"arg{_seq}.utf8"
    p.write_bytes(text.encode("utf-8"))
    return "@" + str(p)
