"""SoC reference reset contract, not actual G2 reset controller or boot path.

Ambiq DS-A510B-1p1p0 (June 2026), Table 7, pp. 58,60.
Group-level reset effects only; never infer individual registers or RAM retention.
"""
from dataclasses import dataclass
from enum import Enum

class Level(Enum):
    SYSRESETN="SYSRESETn"
    POR="POR"
    POI="POI"
    POA="POA"

@dataclass(frozen=True)
class Effects:
    core_gpio_peripherals: bool
    debug: bool
    clockgen_partial_info_reload: bool
    rtc_stimer: bool
    cpu_clock_hz: int|None
    delay_us: int|None
    full_clockgen: bool

def effects(level):
    if not isinstance(level,Level): raise ValueError("unknown reset level")
    # None means not established here, not zero latency or a clock setting.
    return {
        Level.SYSRESETN:Effects(True,False,False,False,None,None,False),
        Level.POR:Effects(True,True,False,False,96_000_000,500,False),
        Level.POI:Effects(True,True,True,False,None,None,False),
        Level.POA:Effects(True,True,True,True,None,None,True),
    }[level]

class PendingPOR:
    """One isolated reference POR request; integer virtual microseconds.

    This does not reset a CPU, simulate electrical edges, or resolve competing
    requests. Those require actual reset-controller evidence and integration.
    """
    def __init__(self,trigger_us):
        if type(trigger_us) is not int or trigger_us<0: raise ValueError("invalid virtual time")
        self._trigger=trigger_us
        self._last=trigger_us
        self._delivered=False
    @property
    def deadline_us(self): return self._trigger+effects(Level.POR).delay_us
    def advance(self,now_us):
        if type(now_us) is not int or now_us<self._last: raise ValueError("nonmonotonic virtual time")
        self._last=now_us
        if self._delivered or now_us<self.deadline_us: return None
        self._delivered=True
        return effects(Level.POR)
