"""GPIO output latch reference subset, no electrical or mux emulation."""
import hashlib
from pathlib import Path
import re
from .pincfg_reference import PinConfig,BASE,REF
BANKS=7
REGS={"WT":0x40010420,"WTS":0x4001043c,"WTC":0x40010458,"EN":0x40010474,"ENS":0x40010490,"ENC":0x400104ac}
def decode(address):
    if type(address) is not int:raise ValueError("bad address")
    for name,base in REGS.items():
        if 0<=address-base<4*BANKS and (address-base)%4==0:return name,(address-base)//4
    raise ValueError("unknown output register")
class Output:
    def __init__(self):self.config=PinConfig();self.reset()
    def reset(self):
        self.config.reset();self.wt=[0]*BANKS;self.en=[0]*BANKS
    def read(self,address):
        reg,i=decode(address)
        if reg=="WT":return self.wt[i]
        if reg=="EN":return self.en[i]
        raise ValueError("read status via WT/EN")
    def write(self,address,value):
        reg,i=decode(address)
        if type(value) is not int or not 0<=value<=0xffffffff:raise ValueError("invalid word")
        if reg=="WT":raise ValueError("direct WT write not qualified")
        if reg=="EN":self.en[i]=value
        elif reg=="ENS":self.en[i]|=value
        elif reg=="ENC":self.en[i]&=~value
        else:
            enabled=0
            for bit in range(32):
                if not value&(1<<bit):continue
                cfg=self.config.read(BASE+4*(i*32+bit))
                if cfg&0x08000000 or cfg&15!=3:raise ValueError("alternate/forced output unqualified")
                mode=(cfg>>8)&3
                if mode==1 or (mode==3 and self.en[i]&(1<<bit)):enabled|=1<<bit
                elif mode==2:raise ValueError("open drain dynamics unqualified")
            if reg=="WTS":self.wt[i]|=enabled
            elif reg=="WTC":self.wt[i]&=~enabled
def verify_sdk(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=REF["source"]["blob"]:raise ValueError("SDK identity")
    doc=raw.decode()
    for reg,base in REGS.items():
        for i in range(BANKS):
            name=f"{reg}{i}"
            a=doc.index('id="'+name+'"');b=doc.index('class="panel-title"',a+40)
            s=" ".join(re.sub(r"<[^>]+>"," ",doc[a:b]).split())
            if f"0x{base+4*i:08x}" not in s.lower() or name+" 0x0" not in s:raise ValueError("register source mismatch")
            if reg in ("WTS","WTC") and ("enabled for output" not in s or "no effect" not in s):raise ValueError("output semantics")
            if reg in ("ENS","ENC") and "no effect" not in s:raise ValueError("enable semantics")
    return len(REGS)*BANKS
if __name__=="__main__":
    import sys
    print("Verified output register slots:",verify_sdk(sys.argv[1]))
