"""Conservative Apollo510B ERR014/043/044 guards, not physical fault emulation."""
def flag(value):
    if type(value) is not bool:raise ValueError("unknown state")
    return value
def dtcm_dma(address,size,*,powered,deep_sleep):
    if type(address) is not int or type(size) is not int or size<=0 or not 0x20000000<=address<address+size<=0x20080000:raise ValueError("DTCM bounds")
    if not flag(powered) or flag(deep_sleep) or address//4096!=(address+size-1)//4096:raise ValueError("ERR014")
    return True
def mram_concurrent(*,write,axi_burst_read):
    if flag(write) & flag(axi_burst_read):raise ValueError("ERR043 read corruption risk")
    return True
def mram_reset(level,*,nvm0_on,nvm1_on):
    if level not in ("POR","POI","POA","SYSRESETn"):raise ValueError("unknown reset")
    a,b=flag(nvm0_on),flag(nvm1_on)
    if level in ("POR","POI") and a and not b:raise ValueError("ERR044 controller hang risk")
    return True
