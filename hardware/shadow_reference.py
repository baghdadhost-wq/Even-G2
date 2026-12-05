"""Read-only SHADOWVALID reference. No fabricated provisioning or boot success."""
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
ADDRESS=0x400201bc
SDK_BLOB="6f5f288f18cf98d1e2d0f78227e3bfa040123a73"
RESET_REFERENCE=2
KNOWN_MASK=0x1fdb
class UnknownShadow(ValueError): pass
@dataclass(frozen=True)
class ShadowStatus:
    valid: bool
    otp_ready: bool
    info0_otp: bool
    info1_otp: bool
    faults: int
def decode(word):
    if type(word) is not int or not 0<=word<=0xffffffff:raise ValueError("invalid status")
    # Reserved bits are deliberately not interpreted; the supplied raw word is retained.
    return ShadowStatus(bool(word&1),bool(word&64),bool(word&16),bool(word&8),(word>>7)&63)
class ShadowRegister:
    def __init__(self):self._word=None
    def supply_observed_word(self,word):
        decode(word)
        self._word=word
    def invalidate(self):
        self._word=None
    def read(self,address=ADDRESS,width=4):
        if address!=ADDRESS or width!=4 or self._word is None:raise UnknownShadow("unqualified shadow state or access")
        return self._word
    def write(self,*args):raise UnknownShadow("read-only shadow status")
def verify_sdk(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=SDK_BLOB:raise ValueError("SDK identity")
    doc=raw.decode();a=doc.index('id="SHADOWVALID"');b=doc.index('id="SCRATCH0"',a)
    s=" ".join(re.sub(r"<[^>]+>"," ",doc[a:b]).replace("&#160;"," ").split())
    for marker in ("0x400201BC","12:7 OTPBOOTFAULT RO","6 OTPREADY RO","4 INFO0SELOTP RO","3 INFO1SELOTP RO","0 VALID RO","RSVD 0x1 VALID 0x0"):
        if marker not in s:raise ValueError("shadow register source mismatch")
    return RESET_REFERENCE
if __name__=="__main__":
    import sys
    print("SHADOWVALID SDK reset reference (not handoff):",hex(verify_sdk(sys.argv[1])))
