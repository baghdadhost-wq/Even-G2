"""IOM DMA descriptor constraints, no address decode, transfer, completion or IRQ.
The SDK count field prose conflicts with its register-level description; only use width
and explicit external progress observations. Raw target encoding is not decoded here.
"""
from .sdk_register_evidence import verify
from .variant_reference import validate_mapping,IOM_INDICES
BLOB="0d0e4a8c70fd7f876099fe19623c944907693c3a"
REGS={"DMACFG":(0x40050218,("1 DMADIR RW","0 DMAEN RW","P2M = 0x0","M2P = 0x1")),
      "DMATOTCOUNT":(0x4005021c,("11:0 TOTCOUNT RW","number of bytes")),
      "DMATARGADDR":(0x40050220,("31:0 TARGADDR RW","Bits [28:0]","any byte alignment"))}
def descriptor(index,config,count,raw_address):
    if type(index) is not int or index not in IOM_INDICES:raise ValueError("unknown B IOM")
    validate_mapping(f"IOM{index}",0x40050000+index*0x1000,0x1000)
    if any(type(x) is not int for x in (config,count,raw_address)) or not 0<=config<=0xffffffff or config&~0x303 or not 1<=count<=0xfff or not 0<=raw_address<=0x1fffffff:raise ValueError("unqualified descriptor")
    return {"direction":"M2P" if config&2 else "P2M","enabled":bool(config&1),"count":count,"raw_address":raw_address}
def observe_remaining(initial,previous,observed):
    if any(type(x) is not int for x in (initial,previous,observed)) or not 0<=observed<=previous<=initial<=0xfff:raise ValueError("invalid explicit count observation")
    return observed
if __name__=="__main__":
    import sys
    verify(sys.argv[1],BLOB,REGS)
