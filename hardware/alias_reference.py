"""Apollo510B table 4 TCM shared backing reference. Not TrustZone implementation."""
from emulator import ReferenceRAM
ALIASES=((0x10000000,0,0x40000),(0x30000000,0x20000000,0x80000))
def canonical(address,size,*,tz_enabled,secure):
    if type(address) is not int or type(size) is not int or size<=0:raise ValueError("access")
    for alias,base,length in ALIASES:
        if alias<=address<alias+length:
            if address+size>alias+length:raise ValueError("cross alias boundary")
            if type(tz_enabled) is not bool or type(secure) is not bool:raise ValueError("unknown security context")
            if tz_enabled and not secure:raise ValueError("secure alias only")
            return base+address-alias
    return address
class AliasRAM(ReferenceRAM):
    def read_context(self,address,size,**context):
        return self.read(canonical(address,size,**context),size)
    def write_context(self,address,data,**context):
        self.write(canonical(address,len(data),**context),data)
