"""PINCFG-aware input read subset; external levels supplied explicitly, no wiring guess."""
from .pincfg_reference import PinConfig,BASE,COUNT
from .gpio import UnknownInput
RD=0x40010404
class ConfiguredInputs:
    def __init__(self):self.config=PinConfig();self.reset()
    def reset(self):
        self.config.reset();self.levels=[None]*COUNT
    def drive(self,pin,level):
        if type(pin) is not int or not 0<=pin<COUNT or (level is not None and type(level) is not bool):
            raise UnknownInput("invalid external level")
        self.levels[pin]=level
    def read(self,address):
        if type(address) is not int or not RD<=address<RD+28 or (address-RD)%4:
            raise UnknownInput("unsupported input address")
        first=((address-RD)//4)*32;word=0
        for bit in range(32):
            pin=first+bit;cfg=self.config.read(BASE+4*pin)
            # Only documented RDZERO or ordinary GPIO input is modeled.
            if cfg&32:continue
            if cfg&15!=3 or cfg&0x04000000 or not cfg&16:
                raise UnknownInput("input disabled or mux/forced behavior unqualified")
            level=self.levels[pin]
            if level is None:raise UnknownInput("unknown external input")
            word|=int(level)<<bit
        return word
