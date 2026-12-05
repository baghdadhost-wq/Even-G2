"""Isolated future-tick compare reference, with explicit selected-source edges.
Ideal mathematical oracle only: omits ERR029 synchronization delays.
Not eligible for native/stock integration; see stimer_constraints.py.
"""
from .stimer_reference import STimer,BASE,FREEZE,CLEAR,WORD,UnknownTimer
class CompareTimer(STimer):
    def reset(self):
        super().reset()
        self.targets=[None]*8
    def read(self,address):
        if type(address) is int and BASE+0x20<=address<BASE+0x40 and (address-BASE)%4==0:
            target=self.targets[(address-BASE-0x20)//4]
            if target is None:raise UnknownTimer("unprogrammed compare")
            return target
        return super().read(address)
    def write(self,address,value):
        if address==BASE:
            if type(value) is not int or not 0<=value<=WORD or value&~(FREEZE|CLEAR|0xff00|15) or (value&15)>8:
                raise UnknownTimer("unqualified compare config")
            # Clear with active targets has unspecified compare behavior here.
            if value&CLEAR and value&0xff00:raise UnknownTimer("clear while compare active")
            if any(value&(1<<(8+i)) and self.targets[i] is None for i in range(8)):
                raise UnknownTimer("enable without programmed target")
            self.config=value
            if value&CLEAR:self.counter=0
        elif type(address) is int and BASE+0x20<=address<BASE+0x40 and (address-BASE)%4==0:
            if type(value) is not int or not 1<=value<=WORD:raise UnknownTimer("zero or invalid delta")
            if self.config&(FREEZE|CLEAR) or not self.config&15:raise UnknownTimer("compare write without running source")
            self.targets[(address-BASE-0x20)//4]=(self.counter+value)&WORD
        else:super().write(address,value)
    def edges(self,source,count):
        before=self.counter
        super().edges(source,count)
        if self.config&(FREEZE|CLEAR) or self.config&15!=source or not count:return
        for i,target in enumerate(self.targets):
            if target is None or not self.config&(1<<(8+i)):continue
            distance=(target-before)&WORD
            if not distance:distance=1<<32
            if count>=distance:self.status|=1<<i
    @property
    def pending_irqs(self):
        from .variant_reference import irq
        result=[irq(f"STIMER_COMPARE{i}") for i in range(8) if self.pending&(1<<i)]
        if self.pending&0x1f00:result.append(irq("STIMER_CAPTURE_OVERFLOW"))
        return result
