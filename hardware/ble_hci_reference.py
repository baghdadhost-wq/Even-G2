"""Apollo510B BLEC explicit HCI readiness observation. Datasheet p86.
No simulated SPI frames, ACK, timer-based ready, or inferred actual G2 wiring.
"""
MODES={"off","chip_disable","active_rc","active_xtal","sleep","deep_sleep"}
class HCIObservation:
    def __init__(self):
        self.mode=None;self.ready=None
    def observe(self,mode,ready):
        if mode not in MODES or (ready is not None and type(ready) is not bool):raise ValueError("unknown observation")
        if ready is True and mode not in ("active_rc","active_xtal"):raise ValueError("SPI unavailable in observed mode")
        self.mode=mode;self.ready=ready
    def require_transfer(self):
        if self.mode not in ("active_rc","active_xtal") or self.ready is not True:raise ValueError("HCI readiness not observed")
        return True
