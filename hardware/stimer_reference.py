"""Known STIMER counter and software interrupt subset driven by explicit input edges.
No inferred real clock, compare/capture, retention, or unknown offset 0x5c.
"""
import hashlib
from pathlib import Path
import re
BASE=0x40008800
SDK_BLOB="b4cb113c29d8e234a4d7bcb4a7d18ee6a0860796"
FREEZE=1<<31
CLEAR=1<<30
WORD=0xffffffff
INTMASK=0x1fff
class UnknownTimer(ValueError): pass
class STimer:
    def __init__(self):self.reset()
    def reset(self):
        self.config=FREEZE;self.counter=0;self.enable=0;self.status=0
    def read(self,address):
        if address==BASE:return self.config
        if address==BASE+4:return self.counter
        if address==BASE+0x100:return self.enable
        if address==BASE+0x104:return self.status
        raise UnknownTimer("unqualified timer address")
    def write(self,address,value):
        if type(value) is not int or not 0<=value<=WORD:raise UnknownTimer("bad word")
        if address==BASE:
            # Compare enables are rejected, not silently dropped.
            if value&~(FREEZE|CLEAR|15) or value&15>8:raise UnknownTimer("unqualified config")
            self.config=value
            if value&CLEAR:self.counter=0
        elif address in (BASE+0x100,BASE+0x108,BASE+0x10c):
            if value&~INTMASK:raise UnknownTimer("reserved interrupt bit")
            if address==BASE+0x100:self.enable=value
            elif address==BASE+0x108:self.status&=~value
            else:self.status|=value
        else:raise UnknownTimer("unqualified timer write")
    def edges(self,source,count):
        if type(source) is not int or not 1<=source<=8 or type(count) is not int or count<0:
            raise UnknownTimer("invalid edge source/count")
        if self.config&(FREEZE|CLEAR) or self.config&15!=source:return
        total=self.counter+count
        if total>WORD:self.status|=1<<8
        self.counter=total&WORD
    @property
    def pending(self):return self.enable&self.status
def verify_sdk(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=SDK_BLOB:raise ValueError("SDK identity")
    doc=raw.decode();s=" ".join(re.sub(r"<[^>]+>"," ",doc).replace("&#160;"," ").split())
    for marker in ("0x40008800","0x40008804","FREEZE 0x1 CLEAR 0x0","0x40008900","0x40008904","0x40008908","0x4000890C","0x40008858"):
        if marker not in s:raise ValueError("timer source mismatch")
    if re.search(r"0x4000885c|0x0000005c",s,re.I):raise ValueError("unknown offset requires review")
    return True
if __name__=="__main__":
    import sys
    verify_sdk(sys.argv[1]);print("STIMER documented subset verified; 0x5c not defined")
