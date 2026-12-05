"""Apollo510 SDK memory power observation, not electrical or retention simulation."""
from .sdk_register_evidence import verify
BLOB="ba786c310085c21827963b09c629ad90d0538ecf"
REGS={"MEMPWREN":(0x40021014,("5 PWRENROM RW","4 PWRENNVM1 RW","3 PWRENNVM RW","2:0 PWRENTCM RW","Only 3 Combinations")),
"MEMPWRSTATUS":(0x40021018,("7 PWRSTROM RO","6 PWRSTNVM1 RO","4 PWRSTCACHE RO","3 PWRSTNVM0 RO","2:0 PWRSTTCM RO","lag time")),
"MEMRETCFG":(0x4002101c,("1 NVMPWDSLP RW","0 TCMPWDSLP RW","memory is not retained"))}
TCM={0:(0,0),1:(32768,131072),3:(131072,262144),7:(262144,524288)}
def decode_request(w):
    if type(w) is not int or not 0<=w<=63 or w&7 not in TCM or (w&16 and not w&8):raise ValueError("unqualified request")
    return {"rom":bool(w&32),"nvm0":bool(w&8),"nvm1":bool(w&16),"tcm":TCM[w&7]}
def decode_status(w):
    if type(w) is not int or not 0<=w<=255 or w&32 or w&7 not in TCM:raise ValueError("unqualified observed status")
    return {"rom":bool(w&128),"nvm0":bool(w&8),"nvm1":bool(w&64),"cache":bool(w&16),"tcm":TCM[w&7]}
def retention(w,*,dma_tcm):
    if type(w) is not int or not 0<=w<=3 or type(dma_tcm) is not bool or (w&1 and dma_tcm):raise ValueError("unqualified sleep request")
    return {"tcm_retained_if_enabled":not bool(w&1),"nvm_power_down_requested":bool(w&2)}
def settled(request,observed):
    if observed is None:return False
    a,b=decode_request(request),decode_status(observed)
    return all(b[k]==v for k,v in a.items())
if __name__=="__main__":
    import sys
    verify(sys.argv[1],BLOB,REGS)
