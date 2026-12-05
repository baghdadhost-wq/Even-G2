"""Display fetch bounds, not GPU emulation or a panel configuration.
Apollo510B DS-A510B-1p1p0 pp140-142: ERR002, ERR039.
Only uncompressed packed RGB/grayscale reference layouts.
"""
from dataclasses import dataclass
FORMATS={"RGBX8888":4,"XRGB8888":4,"RGB888":3,"RGBX5551":2,"RGB565":2,"RGB232":1,"LUT8":1,"Grayscale":1}
@dataclass(frozen=True)
class Layer:
    memory:str
    address:int
    width:int
    height:int
    stride:int
    format:str
class UnqualifiedDisplay(ValueError):pass
def validate(layers,regions):
    if not 1<=len(layers)<=4:raise UnqualifiedDisplay("layer count")
    names=set()
    result=[]
    for l in layers:
        if l.format not in FORMATS or l.memory not in regions:raise UnqualifiedDisplay("unknown format or memory")
        if any(type(v) is not int for v in (l.address,l.width,l.height,l.stride)) or not 1<=l.width<=1920 or not 1<=l.height<=1080:raise UnqualifiedDisplay("invalid reference geometry")
        bpp=FORMATS[l.format]
        # Conservative guard: both dimensions aligned, not a claim of exact erratum implementation.
        if bpp!=4 and (l.width%4 or l.height%4):raise UnqualifiedDisplay("ERR039 alignment unqualified")
        row=l.width*bpp
        if l.stride<row:raise UnqualifiedDisplay("stride shorter than row")
        size=(l.height-1)*l.stride+row
        base,length=regions[l.memory]
        if not base<=l.address or l.address+size>base+length:raise UnqualifiedDisplay("fetch exceeds supplied existing region")
        names.add(l.memory);result.append(size)
    if "mram" in names and len(names)>1:raise UnqualifiedDisplay("ERR002 mixed MRAM fetch")
    return result
