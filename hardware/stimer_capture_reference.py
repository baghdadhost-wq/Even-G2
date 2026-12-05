"""Explicit STIMER capture reference. No physical pin selection or IRQ timing."""
from .sdk_register_evidence import verify
BLOB="b4cb113c29d8e234a4d7bcb4a7d18ee6a0860796"
REGS={}
for i in range(4):
    REGS[f"SCAPCTRL{i}"]=(0x40008810+4*i,(f"9 CAPTURE{i} RW",f"8 STPOL{i} RW",f"7:0 STSEL{i} RW","CAPLH = 0x0","CAPHL = 0x1"))
    REGS[f"SCAPT{i}"]=(0x40008840+4*i,(f"31:0 SCAPT{i} RO","counter is copied"))
REGS["STMINTSTAT"]=(0x40008904,tuple(f"{9+i} CAPTURE{c} RW" for i,c in enumerate("ABCD")))
class Capture:
    def __init__(self):
        self.config={};self.levels={};self.values={};self.status=0
    def configure(self,ch,word):
        if type(ch) is not int or not 0<=ch<4 or type(word) is not int or not 0<=word<=0x3ff:raise ValueError("capture configuration")
        self.config[ch]=word
    def observe(self,pin,level,counter):
        if type(pin) is not int or not 0<=pin<=255 or type(level) is not bool or type(counter) is not int or not 0<=counter<=0xffffffff:raise ValueError("capture observation")
        old=self.levels.get(pin);self.levels[pin]=level
        if old is None or old==level:return
        for ch,w in self.config.items():
            if w&0x200 and w&255==pin and level!=bool(w&0x100):
                self.values[ch]=counter;self.status|=1<<(9+ch)
    def read(self,ch):
        if type(ch) is not int or ch not in self.values:raise ValueError("no captured observation")
        return self.values[ch]
if __name__=="__main__":
    import sys
    verify(sys.argv[1],BLOB,REGS)
