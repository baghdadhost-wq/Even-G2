"""Strict pinned SDK register documentation validation (no behavior inference)."""
import hashlib,re
from pathlib import Path
def verify(path,blob,registers):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=blob:raise ValueError("SDK identity")
    s=raw.decode()
    for name,(address,terms) in registers.items():
        start=s.index('id="'+name+'"')
        end=s.find('<h3 id="',start)
        section=re.sub(r"\s+"," ",re.sub(r"<[^>]*>"," ",s[start:end if end>=0 else len(s)])).lower()
        if f"0x{address:08x}" not in section or any(t.lower() not in section for t in terms):
            raise ValueError("source mismatch "+name)
    return True
