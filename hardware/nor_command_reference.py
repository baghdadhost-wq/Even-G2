"""Logical NOR command transport fixture, not MSPI MMIO or physical flash.
Pinned Blackwall candidate command subset. Explicit 4-byte mode, no guessed chip
identity, clock or completion; underlying window geometry supplied by caller.
"""
from .nor_window_reference import NorWindow
class NorCommands:
    def __init__(self,window,*,status_base):
        if not isinstance(window,NorWindow) or type(status_base) is not int or status_base not in (0,0x40):raise ValueError("explicit idle status")
        self.window=window;self.base=status_base;self.four=False
    def transfer(self,frame,read_length=0):
        if type(frame) is not bytes or not frame or type(read_length) is not int or read_length<0:raise ValueError("frame")
        op=frame[0];w=self.window
        if op==5 and len(frame)==1 and read_length==1:return bytes([self.base|(2 if w.wel else 0)|(1 if w.pending is not None else 0)])
        if w.pending is not None:raise ValueError("busy")
        if op in (6,4,0xb7) and len(frame)==1 and not read_length:
            if op==6:w.enable_write()
            elif op==4:w.wel=False
            else:self.four=True
            return b""
        if not self.four or len(frame)<5:raise ValueError("unqualified address mode")
        a=int.from_bytes(frame[1:5],"big")
        if op==2 and len(frame)>5 and not read_length:w.program(a,frame[5:])
        elif op==0x20 and len(frame)==5 and not read_length:w.erase(a)
        else:raise ValueError("unqualified opcode or frame")
        return b""
    def observe_completion(self):self.window.observe_completion()
    def reset(self):
        self.window.reset();self.four=False
