"""UART stable line-control/divisor decoding only; no actual baud clock or latching."""
from fractions import Fraction
import hashlib,re
from pathlib import Path
from .uart_mmio_reference import SDK_BLOB
def line_control(word):
    if type(word) is not int or not 0<=word<=255:raise ValueError("reserved bits")
    if word&1:raise ValueError("break behavior unqualified")
    parity="none"
    if word&2:parity=("space" if word&4 else "mark") if word&128 else ("even" if word&4 else "odd")
    return {"bits":5+((word>>5)&3),"stop":2 if word&8 else 1,"fifo":bool(word&16),"parity":parity}
def divisor(integer,fraction):
    if type(integer) is not int or type(fraction) is not int or not 1<=integer<=65535 or not 0<=fraction<=63:raise ValueError("unqualified divisor")
    return Fraction(integer*64+fraction,64)
def verify_sdk(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=SDK_BLOB:raise ValueError("SDK identity")
    s=raw.decode();b=s.index("} UART0_Type;");a=s.rindex("typedef struct {",0,b);s=s[a:b]
    for reg,fields in (("IBRD",(("DIVINT",16),)),("FBRD",(("DIVFRAC",6),)),("LCRH",(("BRK",1),("PEN",1),("EPS",1),("STP2",1),("FEN",1),("WLEN",2),("SPS",1)))):
        start=s.index("uint32_t "+reg+";");end=s.index("} "+reg+"_b;",start);part=s[start:end]
        for name,width in fields:
            if not re.search(r"\b"+name+r"\s*:\s*"+str(width)+r"\s*;",part):raise ValueError("field mismatch")
if __name__=="__main__":
    import sys
    verify_sdk(sys.argv[1])
