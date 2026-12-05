"""Apollo510B reference capability guard, not a physical G2 configuration.
DS-A510B-1p1p0, tables 3 and 5, pages 31-32, 36-37.
Only selected documented regions; absence from this list is not proof of reservation.
"""
IOM_INDICES=(0,1,2,3,4,5,7)
REGIONS={**{f"IOM{i}":(0x40050000+0x1000*i,0x1000) for i in IOM_INDICES},
         "MSPI0":(0x40060000,0x400),"MSPI1":(0x40061000,0x400),
         "GPU":(0x40090000,0x10000),"DISPLAY":(0x400a0000,0x8000),
         "DISPLAY_PHY":(0x400a8000,0x8000),
         "UART0":(0x40039000,0x400),"UART1":(0x4003a000,0x400),
         "UART2":(0x4003b000,0x400),"UART3":(0x4003c000,0x400)}
IRQ={**{f"IOM{i}":6+i for i in IOM_INDICES},"MSPI0":20,"MSPI1":21,
     "GPU":28,"DISPLAY":29,"DISPLAY_PHY":30,
     **{f"UART{i}":15+i for i in range(4)},
     **{f"STIMER_COMPARE{i}":32+i for i in range(8)},"STIMER_CAPTURE_OVERFLOW":40}
RESERVED=((0x40056000,0x40057000),(0x40061400,0x40070000))
class UnqualifiedPeripheral(ValueError):pass
def locate(address,width=4):
    if type(address) is not int or type(width) is not int or width not in (1,2,4) or address%width:
        raise UnqualifiedPeripheral("invalid access")
    for name,(start,size) in REGIONS.items():
        if start<=address and address+width<=start+size:return name,address-start
    raise UnqualifiedPeripheral("outside selected Apollo510B regions")
def irq(name):
    if name not in IRQ:raise UnqualifiedPeripheral("unknown or reserved IRQ")
    return IRQ[name]
def validate_mapping(name,start,size,irq_number=None):
    if REGIONS.get(name)!=(start,size):raise UnqualifiedPeripheral("unqualified region")
    if irq_number is not None and IRQ.get(name)!=irq_number:raise UnqualifiedPeripheral("unqualified IRQ")
    return True
