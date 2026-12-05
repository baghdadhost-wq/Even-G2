"""Verify CMSIS MSPI interrupt layout and keep unknown STIMER offset unqualified."""
import hashlib,re,sys
from pathlib import Path
def offsets(s,typ):
    end=s.index("} "+typ+";");start=s.rindex("typedef struct {",0,end);pos=0;out={}
    for line in s[start:end].splitlines():
        m=re.match(r"^    __I(?:OM|M|O) uint32_t\s+(\w+);",line)
        r=re.match(r"^  __IM\s+uint32_t\s+RESERVED\w*(?:\[(\d+)\])?;",line)
        if m:out[m[1]]=pos;pos+=4
        elif r:pos+=4*int(r[1] or 1)
    return out
def verify(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!="a63686ff4feb43e97a33fcc0787e76b748a783e6":raise ValueError("CMSIS blob")
    s=raw.decode();o=offsets(s,"MSPI0_Type")
    if any(o.get(k)!=v for k,v in {"INTEN":0x200,"INTSTAT":0x204,"INTCLR":0x208,"INTSET":0x20c}.items()) or not re.search(r"MSPI0_INTEN_CMDCMP_Pos\s+\(0UL\)",s) or not re.search(r"MSPI1_IRQn\s*=\s*21,",s):raise ValueError("MSPI IRQ layout")
    if any(o.get(k)!=v for k,v in {"DMACFG":0x100,"DMASTAT":0x104,"DMATARGADDR":0x108,"DMADEVADDR":0x10c,"DMATOTCOUNT":0x110}.items()):raise ValueError("DMA layout")
    for pattern in (r"MSPI0_DMACFG_DMAEN_EN\s*=\s*3,",r"MSPI0_DMACFG_DMADIR_P2M\s*=\s*0,",r"MSPI0_DMACFG_DMADEV_DEV0\s*=\s*0,",r"MSPI0_INTEN_DCMP_Pos\s+\(6UL\)"):
        if not re.search(pattern,s):raise ValueError("DMA source mismatch")
    t=offsets(s,"STIMER_Type")
    if t.get("HALSTATES")!=0x58 or 0x5c in t.values() or t.get("STMINTEN")!=0x100:raise ValueError("STIMER boundary")
if __name__=="__main__":verify(sys.argv[1])
