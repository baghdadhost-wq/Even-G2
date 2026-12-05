"""DSI reference format and timing-count constraints, not physical panel setup."""
from .sdk_register_evidence import verify
BLOB="7c2310f6d4b72eb9347af146a4ec492bcc3f67ec"
REGS={"VIDEOMODEFMT":(0x400a8058,("1:0 VIDEMDFMT RW","NONBURSTPULSE = 0x1","NONBURSTEVENTS = 0x2","BURST = 0x3")),
      "DATALANEHILOSWCNT":(0x400a8044,("15:0 DATALHLSWCNT RW","4 * Tlpx","THS_prep","THS_zero","4 byteclk")),
      "DATALANEPOLSWAP":(0x400a80a0,("3:0 DATALNPOLSWAP RW","LANE0 = 0x1","LANE1 = 0x2","LANE2 = 0x4","LANE3 = 0x8"))}
def video_counts(mode,active,rgb_words):
    if any(type(x) is not int for x in (mode,active,rgb_words)) or mode not in (1,2,3) or min(active,rgb_words)<=0:raise ValueError("unknown mode/count")
    if (mode in (1,2) and active!=rgb_words) or (mode==3 and active<=rgb_words):raise ValueError("active count constraint")
    return True
def switch_count(programmed,tlpx,prep,zero):
    if any(type(x) is not int or x<0 for x in (programmed,tlpx,prep,zero)) or programmed>0xffff or prep>255 or zero>255:raise ValueError("unknown timing field")
    minimum=4*tlpx+prep+zero+4
    if programmed<minimum:raise ValueError("insufficient byte clocks")
    return minimum
def polarity_mask(mask):
    if type(mask) is not int or not 0<=mask<=15:raise ValueError("reserved polarity bits")
    return tuple(i for i in range(4) if mask&(1<<i))
if __name__=="__main__":
    import sys
    verify(sys.argv[1],BLOB,REGS)
