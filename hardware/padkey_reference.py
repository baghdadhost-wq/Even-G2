"""Documented PADKEY subset; no pin write or electrical emulation."""
import hashlib
import json
from pathlib import Path
import re
REFERENCE=json.loads(Path(__file__).with_suffix(".json").read_text())
class PadKey:
    def __init__(self):self.reset()
    def reset(self):self._key=0
    @property
    def unlocked(self):return self._key==0x73
    def read(self):return self._key
    def write(self,value):
        if type(value) is not int or value not in (0,0x73):raise ValueError("unqualified key")
        self._key=value
def verify_sdk(path):
    data=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()!=REFERENCE["source"]["blob"]:
        raise ValueError("GPIO SDK blob identity mismatch")
    doc=data.decode()
    a=doc.index('id="PADKEY"');b=doc.index('id="RD0"',a)
    section=" ".join(re.sub(r"<[^>]+>"," ",doc[a:b]).replace("&#160;"," ").split())
    for x in ("0x40010400","0x73","PADKEY 0x0","unlock"):
        if x not in section:raise ValueError("GPIO source mismatch")
    return True
if __name__=="__main__":
    import sys
    if not verify_sdk(sys.argv[1]):raise SystemExit(1)
    print("PADKEY source identity and key verified")
