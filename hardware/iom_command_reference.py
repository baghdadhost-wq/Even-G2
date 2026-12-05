"""IOM command descriptor reference, not SPI/I2C transfer or sensor emulation."""
from .sdk_register_evidence import verify
from .variant_reference import IOM_INDICES
BLOB="0d0e4a8c70fd7f876099fe19623c944907693c3a"
REGS={"CMD":(0x40050120,("31:24 OFFSETLO RW","21:20 CMDSEL RW","19:8 TSIZE RW","7 CONT RW","6:4 OFFSETCNT RW","3:0 CMD RW","WRITE = 0x1","READ = 0x2","highest byte first")),
      "CMDSTAT":(0x4005012c,("19:8 CTSIZE RO","7:5 CMDSTAT RO","ERR = 0x1","ACTIVE = 0x2","IDLE = 0x4","WAIT = 0x6")),
      "SUBMODCTRL":(0x4005011c,("4 SMOD1EN RW","0 SMOD0EN RW","Only a sigle submodule"))}
def decode(index,word,offset_high,*,mode):
    if type(index) is not int or index not in IOM_INDICES or mode not in ("spi","i2c") or any(type(x) is not int or not 0<=x<=0xffffffff for x in (word,offset_high)):raise ValueError("descriptor")
    command=word&15;n=(word>>4)&7;size=(word>>8)&0xfff;select=(word>>20)&3
    if word&0xc00000 or command not in (1,2) or n>5 or size==0 or (mode=="i2c" and select):raise ValueError("unqualified command")
    offset=((offset_high<<8)|(word>>24)).to_bytes(5,"big")
    return {"operation":"write" if command==1 else "read","offset":offset[5-n:],"size":size,"continue":bool(word&128),"chip_select":select if mode=="spi" else None}
def status(word):
    if type(word) is not int or not 0<=word<=0xfffff:raise ValueError("status reserved bits")
    code=(word>>5)&7
    if code not in (1,2,4,6):raise ValueError("unqualified status")
    return {"state":{1:"error",2:"active",4:"idle",6:"wait"}[code],"remaining":(word>>8)&0xfff,"command":word&31}
if __name__=="__main__":
    import sys
    verify(sys.argv[1],BLOB,REGS)
