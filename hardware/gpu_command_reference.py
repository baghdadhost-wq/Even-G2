"""GPU command-list descriptor guard, not execution or status simulation."""
from .sdk_register_evidence import verify
BLOB="585ff1e665601575ca847f01499f2d27f79143b3"
REGS={"CMDLISTADDR":(0x400900f0,("31:0 BASEPTR RW","Command list base pointer")),
      "CMDLISTSIZE":(0x400900f4,("31:0 LISTWORDS RW","length in words")),
      "DRAWCMD":(0x40090100,("2:0 START RW","PIXEL = 0x0","LINE = 0x1","RECT = 0x2","TRI = 0x3","QUAD = 0x4"))}
def command_span(base,words,region):
    # Alignment/nonempty requirements are conservative diagnostic constraints.
    if any(type(x) is not int for x in (base,words)) or not 0<=base<=0xffffffff or base%4 or not 1<=words<=0xffffffff:raise ValueError("descriptor")
    lo,hi=region
    if type(lo) is not int or type(hi) is not int or not 0<=lo<hi<=1<<32:raise ValueError("region")
    end=base+4*words
    if not lo<=base<end<=hi:raise ValueError("command list out of supplied memory")
    return base,end
def classify_draw(word):
    if type(word) is not int or word not in (0,1,2):raise ValueError("unqualified or conditional draw command")
    return ("pixel","line","rectangle")[word]
if __name__=="__main__":
    import sys
    verify(sys.argv[1],BLOB,REGS)
