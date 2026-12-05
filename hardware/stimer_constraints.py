"""ERR029 usage constraints, not a silicon transition simulation.
DS-A510B-1p1p0 p.78; clocks are explicit STIMER edges, not CPU cycles.
"""
from .reset_reference import Level
class TimingUnknown(ValueError):pass
class CompareConstraints:
    def __init__(self):
        self.edge=0;self.last_write=None;self.writes={};self.config_write=None
    def advance(self,edges):
        if type(edges) is not int or edges<0:raise TimingUnknown("invalid edge count")
        self.edge+=edges
    def config(self):
        self.config_write=self.edge
    def program(self,channel,delta,*,config_change=False):
        if type(channel) is not int or not 0<=channel<8 or type(delta) is not int or not (6 if config_change else 4)<=delta<=0xffffffff:
            raise TimingUnknown("compare delta outside documented constraint")
        if self.last_write is not None and self.edge-self.last_write<2:
            raise TimingUnknown("back-to-back compare writes unqualified")
        self.last_write=self.edge;self.writes[channel]=self.edge
    def read_ready(self,channel):
        return channel in self.writes and self.edge-self.writes[channel]>=3
    def config_settled(self):
        return self.config_write is not None and self.edge-self.config_write>=2
    @staticmethod
    def irq_delay_edges():return 1
def counter_after_reset(value,level):
    if type(value) is not int or not 0<=value<=0xffffffff or not isinstance(level,Level):raise TimingUnknown("bad reset")
    # Counter retention only; no implied retention of all control registers.
    return 0 if level==Level.POA else value
