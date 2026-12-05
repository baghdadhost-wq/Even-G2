"""RD0-RD4 input-only candidate. Not physical pin or IRQ qualification."""
BASE=0x40010404
MASK=0xffffffff
class UnknownInput(ValueError): pass
class GPIOInputBanks:
    def __init__(self): self.reset()
    def reset(self): self._banks=[(0,0)]*5
    def drive(self,bank,value,known):
        if type(bank) is not int or not 0<=bank<5: raise ValueError("unknown bank")
        if any(type(x) is not int or not 0<=x<=MASK for x in (value,known)):
            raise ValueError("invalid bank word")
        if value & ~known: raise ValueError("value supplied for unknown input")
        self._banks[bank]=(value,known)
    def read(self,address,width=4):
        if type(address) is not int or width!=4 or address<BASE or address>BASE+16 or (address-BASE)%4:
            raise UnknownInput("unsupported GPIO read")
        value,known=self._banks[(address-BASE)//4]
        if known!=MASK: raise UnknownInput("partially unknown bank")
        return value
    def write(self,address,value): raise UnknownInput("input register writes unsupported")
