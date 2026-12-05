"""Apollo510B dedicated BLEC pin restrictions, datasheet rev1.1.0 pp87,92.
No assumed external EM9305, host link instance, BLE protocol, or board wiring.
"""
INTERNAL_RESERVED=frozenset({15,136})
BLE_ENABLE=93
class UnknownPin(ValueError):pass
def allow_general_external_use(pin):
    if type(pin) is not int or not 0<=pin<224:raise UnknownPin("invalid logical slot")
    if pin in INTERNAL_RESERVED or pin==BLE_ENABLE:raise UnknownPin("BLEC dedicated/reserved pin")
    # Non-reserved is not proof of bonding or permission to drive.
    raise UnknownPin("physical bonding and wiring unqualified")
def classify(pin):
    if type(pin) is not int or not 0<=pin<224:raise UnknownPin("invalid logical slot")
    if pin in INTERNAL_RESERVED:return "internal_reserved"
    if pin==BLE_ENABLE:return "ble_enable"
    return "unknown"
class BLEEnableObservation:
    def __init__(self):self.level=None
    def observe(self,level):
        if level is not None and type(level) is not bool:raise ValueError("invalid level")
        self.level=level
    @property
    def state(self):
        if self.level is False:return "not_operational"
        if self.level is True:return "initialization_requested_readiness_unknown"
        return "unknown"
