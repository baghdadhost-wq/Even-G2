"""Apollo510 SDK GPU surface register subset; not a rendering engine.
Apollo510B region checked separately. No reset, power, status, command or DMA inference.
Only explicitly written surface words; bounds are diagnostic, not silicon faults.
"""
import hashlib,re
from pathlib import Path
from .variant_reference import validate_mapping
SDK_BLOB="585ff1e665601575ca847f01499f2d27f79143b3"
REGS={16*i+4*j:f"TEX{i}{name}" for i in range(4) for j,name in enumerate(("BASE","STRIDE","RES"))}
BPP={0:4,1:4,2:4,3:4,4:2,5:2,9:1}
class UnqualifiedGPU(ValueError):pass
def word(value):
    if type(value) is not int or not 0<=value<=0xffffffff:raise UnqualifiedGPU("not a 32-bit word")
    return value
class SurfaceRegisters:
    def __init__(self):
        validate_mapping("GPU",0x40090000,0x10000,28)
        self._words={}
    def write(self,offset,value):
        if type(offset) is not int or offset not in REGS:raise UnqualifiedGPU("unqualified GPU register")
        word(value)
        if offset%16==0 and value%4:raise UnqualifiedGPU("base alignment")
        self._words[offset]=value
    def read(self,offset):
        if type(offset) is not int or offset not in self._words:raise UnqualifiedGPU("unknown register state")
        return self._words[offset]
    def bounds(self,index,region):
        if type(index) is not int or not 0<=index<4:raise UnqualifiedGPU("surface index")
        base,packed,res=(self.read(16*index+4*j) for j in range(3))
        fmt,mode=packed>>24,(packed>>16)&255
        stride=packed&65535
        if stride>=32768:stride-=65536
        width,height=res&65535,res>>16
        if fmt not in BPP or mode not in (0,1) or not width or not height:raise UnqualifiedGPU("unqualified layout")
        row=width*BPP[fmt]
        if abs(stride)<row:raise UnqualifiedGPU("overlapping or short scanlines")
        start,end=region
        if type(start) is not int or type(end) is not int or not 0<=start<end<=1<<32:raise UnqualifiedGPU("invalid supplied region")
        last=base+(height-1)*stride
        lo,hi=min(base,last),max(base,last)+row
        if not start<=lo<hi<=end:raise UnqualifiedGPU("surface exceeds supplied region")
        return lo,hi
def verify_sdk(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=SDK_BLOB:raise ValueError("SDK identity")
    s=raw.decode()
    for offset,name in REGS.items():
        start=s.index('id="'+name+'"')
        end=s.find('<h3 id="',start)
        if end<0:raise ValueError("section boundary")
        section=re.sub(r"\s+"," ",re.sub(r"<[^>]*>"," ",s[start:end]))
        if f"0x{0x40090000+offset:08X}" not in section.upper().replace("0X","0x"):raise ValueError("address mismatch "+name)
        fields={"BASE":(f"31:0 {(\"Base\",\"Base\",\"Drawing\",\"Image\")[offset//16]} RW","word aligned"),"STRIDE":("31:24 IMGFMT RW","23:16 IMGMODE RW","15:0 IMGSTRD RW","stride (signed)","RGBX8888 = 0x0","RGBA8888 = 0x1","XRGB8888 = 0x2","ARGB8888 = 0x3","RGBA565 = 0x4","RGBA5551 = 0x5","L8 = 0x9","POINTSAMPLE = 0x0","BILINEARFILTERING = 0x1"),"RES":("31:16 RESY RW","15:0 RESX RW")}
        for suffix,terms in fields.items():
            if name.endswith(suffix) and any(term.lower() not in section.lower() for term in terms):raise ValueError("field mismatch "+name)
    return True
if __name__=="__main__":
    import sys
    verify_sdk(sys.argv[1]);print("Pinned GPU surface register source verified")
