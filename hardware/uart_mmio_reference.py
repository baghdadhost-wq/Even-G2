"""Isolated UART word-MMIO subset, pinned Apollo510 CMSIS header; B map checked separately.
Explicit stable FIFO mode and observed modem/shift state; no baud, IRQ or wire simulation.
"""
import hashlib,re
from pathlib import Path
from .uart_fifo_reference import UARTQueues,FIFOUnavailable
SDK_BLOB="a63686ff4feb43e97a33fcc0787e76b748a783e6"
DR=0
FR=0x18
class UARTMMIO(UARTQueues):
    def __init__(self,index):
        super().__init__(index)
        self.modem=None
        self.shift_busy=None
    def observe_lines(self,modem,shift_busy):
        if type(modem) is not int or not 0<=modem<=7 or type(shift_busy) is not bool:raise FIFOUnavailable("unknown line state")
        self.modem=modem;self.shift_busy=shift_busy
    def read(self,offset):
        if type(offset) is not int:raise FIFOUnavailable("invalid offset")
        if offset==DR:return self.guest_rx()
        if offset==FR:
            if self.modem is None or self.shift_busy is None:raise FIFOUnavailable("line observations required")
            return (self.modem | (int(bool(self.tx) or self.shift_busy)<<3) |
                (int(not self.rx)<<4) | (int(len(self.tx)==32)<<5) |
                (int(len(self.rx)==32)<<6) | (int(not self.tx)<<7) |
                (int(self.shift_busy)<<8))
        raise FIFOUnavailable("unqualified UART read")
    def write(self,offset,value):
        if type(offset) is not int or offset!=DR:raise FIFOUnavailable("unqualified UART write")
        self.guest_tx(value)
def verify_sdk(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=SDK_BLOB:raise ValueError("SDK identity")
    c=raw.decode();b=c.index("} UART0_Type;");a=c.rindex("typedef struct {",0,b);s=c[a:b]
    offset=0;regs={}
    for m in re.finditer(r"^    __IOM uint32_t (\w+);|^  __IM +uint32_t +RESERVED\w*(?:\[(\d+)\])?;",s,re.M):
        if m[1]:regs[m[1]]=offset;offset+=4
        else:offset+=4*int(m[2] or 1)
    if regs.get("DR")!=DR or regs.get("FR")!=FR:raise ValueError("layout mismatch")
    for field in ("DATA","FEDATA","PEDATA","BEDATA","OEDATA","CTS","DSR","DCD","BUSY","RXFE","TXFF","RXFF","TXFE","TXBUSY","FEN"):
        if not re.search(r"\b"+field+r"\s*:",s):raise ValueError("missing field")
    return True
if __name__=="__main__":
    import sys
    verify_sdk(sys.argv[1]);print("UART CMSIS DR/FR layout verified")
