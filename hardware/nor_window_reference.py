"""Isolated NOR candidate window, explicit geometry, no installed-chip claim.
Behavioral subset from pinned Blackwall tools/renode-mspi1-pio.cs, not physical timing.
Program/erase commit only by explicit observation; reset cancels pending operation
in this fixture, not a claim about power-loss atomicity.
"""
class NorWindow:
    def __init__(self,start,length,page,sector,initial):
        if any(type(x) is not int for x in (start,length,page,sector)) or not 0<=start<start+length<=1<<32 or not 0<page<=sector<=length<=16*1024*1024 or sector%page or start%sector or length%sector or type(initial) is not bytes or len(initial)!=length:raise ValueError("explicit geometry and initial bytes required")
        self.start=start;self.length=length;self.page=page;self.sector=sector
        self._data=bytearray(initial);self.wel=False;self.pending=None
    def _span(self,a,n):
        if type(a) is not int or type(n) is not int or not self.start<=a<a+n<=self.start+self.length:raise ValueError("window bounds")
        return a-self.start
    def read(self,a,n):
        i=self._span(a,n);return bytes(self._data[i:i+n])
    def enable_write(self):
        if self.pending is not None:raise ValueError("busy")
        self.wel=True
    def _require(self):
        if not self.wel or self.pending is not None:raise ValueError("not enabled or busy")
    def program(self,a,data):
        self._require()
        if type(data) is not bytes or not 0<len(data)<=self.page:raise ValueError("page length")
        i=self._span(a,1);page=i//self.page*self.page
        self.pending=("program",tuple((page+(i+j)%self.page,v) for j,v in enumerate(data)))
    def erase(self,a):
        self._require()
        i=self._span(a,1);self.pending=("erase",i//self.sector*self.sector)
    def observe_completion(self):
        if self.pending is None:raise ValueError("no pending operation")
        kind,v=self.pending
        if kind=="program":
            for i,b in v:self._data[i]&=b
        else:self._data[v:v+self.sector]=b"\xff"*self.sector
        self.pending=None;self.wel=False
    def reset(self):
        self.pending=None;self.wel=False
    def snapshot(self):
        if self.pending is not None:raise ValueError("pending operation")
        return bytes(self._data)
