"""Apollo510B UART FIFO capacity/order reference (datasheet 1.1.0 p127).
Only storage of externally supplied words; no UART register/baud/error timing,
FIFO overflow silicon behavior, automatic acknowledgement, or FPC wiring.
"""
from collections import deque
from .variant_reference import validate_mapping,irq
class FIFOUnavailable(ValueError):pass
class UARTQueues:
    DEPTH=32
    def __init__(self,index):
        if type(index) is not int or not 0<=index<4:raise ValueError("UART index")
        self.index=index
        self.base=0x40039000+index*0x1000
        self.irq=irq(f"UART{index}")
        validate_mapping(f"UART{index}",self.base,0x400,self.irq)
        self.tx=deque();self.rx=deque()
    def _push(self,queue,value,bits):
        if type(value) is not int or not 0<=value<1<<bits:raise FIFOUnavailable("invalid data")
        if len(queue)>=self.DEPTH:raise FIFOUnavailable("full queue: physical overrun unqualified")
        queue.append(value)
    def _pop(self,queue):
        if not queue:raise FIFOUnavailable("empty queue: hardware read value unqualified")
        return queue.popleft()
    def guest_tx(self,byte):self._push(self.tx,byte,8)
    def take_tx(self):return self._pop(self.tx)
    def supply_rx(self,word):self._push(self.rx,word,12)
    def guest_rx(self):return self._pop(self.rx)
