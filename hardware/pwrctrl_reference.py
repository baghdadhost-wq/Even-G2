"""Register reset reference only; no automatic acknowledgement or clock change."""
import hashlib
import json
from pathlib import Path
import re
REFERENCE=json.loads(Path(__file__).with_suffix(".json").read_text())
ADDRESS=0x40021000
def reset_word(reference=REFERENCE):
    r=reference["register"]
    if r["name"]!="MCUPERFREQ" or r["address"]!=ADDRESS: raise ValueError("wrong register")
    occupied=0;value=0
    for f in r["fields"]:
        l,w,v=f["lsb"],f["width"],f["reset"]
        if not 0<=l<32 or not 1<=w<=32-l or not 0<=v<1<<w: raise ValueError("invalid bit field")
        mask=((1<<w)-1)<<l
        if occupied&mask: raise ValueError("overlap")
        occupied|=mask;value|=v<<l
    if occupied!=0xffffffff or value!=r["reset_word"]: raise ValueError("incomplete or altered reset map")
    return value
def verify_sdk(path):
    data=Path(path).read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
    if blob!=REFERENCE["source"]["blob"]: raise ValueError("SDK source identity mismatch")
    doc=data.decode()
    start=doc.index('id="MCUPERFREQ"')
    end=doc.index('id="DEVPWREN"',start)
    section=re.sub(r"<[^>]+>"," ",doc[start:end])
    section=" ".join(section.replace("&#160;"," ").split())
    for f in REFERENCE["register"]["fields"]:
        # Verify reset table contains each field/value, independently of bit extraction.
        if not re.search(r"\b"+f["name"]+r"\s+0x"+format(f["reset"],"x")+r"\b",section):
            raise ValueError("SDK field reset mismatch: "+f["name"])
    return reset_word()
if __name__=="__main__":
    import sys
    print(hex(verify_sdk(sys.argv[1])))
