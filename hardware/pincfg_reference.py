"""SDK storage subset, not electrical GPIO or a hardware bus fault model."""
import hashlib
import json
from pathlib import Path
import re
from .padkey_reference import PadKey
REF=json.loads(Path(__file__).with_suffix(".json").read_text())
BASE=0x40010000
COUNT=224
MASK=0x0c7fffff

def reset_value(pin):
    return 0 if pin in (20,21) else 3

class PinConfig:
    def __init__(self): self.key=PadKey();self.reset()
    def reset(self):
        self.key.reset()
        self._words=[reset_value(i) for i in range(COUNT)]
    def index(self,address):
        if type(address) is not int or not BASE<=address<BASE+4*COUNT or (address-BASE)%4:
            raise ValueError("unknown PINCFG register")
        return (address-BASE)//4
    def read(self,address):
        return self._words[self.index(address)]
    def write(self,address,value):
        i=self.index(address)
        if not self.key.unlocked:raise ValueError("locked write unqualified")
        if type(value) is not int or value<0 or value&~MASK:raise ValueError("reserved or invalid bits")
        self._words[i]=value

def verify_sdk(path):
    raw=Path(path).read_bytes()
    digest=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if digest!=REF["source"]["blob"]:raise ValueError("SDK blob mismatch")
    doc=raw.decode()
    ids=list(re.finditer(r'id="PINCFG(\d+)"',doc))
    if [int(x[1]) for x in ids]!=list(range(COUNT)):raise ValueError("PINCFG index mismatch")
    for i,m in enumerate(ids):
        end=ids[i+1].start() if i+1<COUNT else doc.index('id="PADKEY"',m.end())
        s=" ".join(re.sub(r"<[^>]+>"," ",doc[m.start():end]).replace("&#160;"," ").split())
        if f"0x{BASE+4*i:08X}" not in s.upper().replace("0X","0x"):raise ValueError("address mismatch")
        # Read bit positions and reset fields independently from the source.
        fields=re.findall(r"(?:^| )(\d+)(?::(\d+))? ([A-Z][A-Z0-9_]+) RW ",s)
        mask=0;reset=0
        for hi,lo,name in fields:
            if name.startswith("RESERVED"):continue
            hi=int(hi);lo=int(lo) if lo else hi
            v=re.search(r"\b"+name+r"\s+0x([0-9a-fA-F]+)\b",s)
            if not v:raise ValueError("missing reset field")
            mask|=((1<<(hi-lo+1))-1)<<lo
            reset|=int(v[1],16)<<lo
        if mask!=MASK or reset!=reset_value(i):raise ValueError(f"PINCFG{i} source mismatch")
    if REF["register_slots"]!=COUNT or REF["documented_mask"]!=MASK or REF["base"]!=BASE:raise ValueError("manifest mismatch")
    return COUNT
if __name__=="__main__":
    import sys
    print("Verified PINCFG slots:",verify_sdk(sys.argv[1]))
