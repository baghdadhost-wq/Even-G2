"""Apollo510B information-space address bounds and availability only.
No provisioning, OTP programming, secrets, inferred erased values, or access bypass.
DS-A510B-1p1p0 pp.37,40-41; ERR022/023.
"""
REGIONS={"NVM_INFO0":(0x42000000,2048),"NVM_INFO1":(0x42002000,6144),
         "OTP2_INFO0":(0x42004000,256),"OTP2_INFO1":(0x42006000,1408)}
class InfoUnavailable(ValueError):pass
class InformationSpace:
    def __init__(self):self._otp_power=None;self._cpu_power=None
    def observe_power(self,*,otp,cpu):
        if any(v is not None and type(v) is not bool for v in (otp,cpu)):
            raise ValueError("invalid observation")
        self._otp_power=otp;self._cpu_power=cpu
    def locate(self,address,size):
        if type(address) is not int or type(size) is not int or size<=0:
            raise InfoUnavailable("invalid access")
        for name,(base,length) in REGIONS.items():
            if base<=address and address+size<=base+length:return name,address-base
        raise InfoUnavailable("reserved or cross-region access")
    def read(self,address,size):
        name,_=self.locate(address,size)
        if name.startswith("OTP"):
            if self._otp_power is False:raise InfoUnavailable("ERR022: unpowered OTP APB hang risk; diagnostic stop")
            if self._otp_power is not True or self._cpu_power is not True:raise InfoUnavailable("OTP/CPU power state unknown or unsupported")
        raise InfoUnavailable("no authorized information-space contents available")
    def write(self,*args):raise InfoUnavailable("programming not modeled")
