"""Decode independently observed OTP request/status. Never equate request to readiness."""
from .info_reference import InformationSpace
from .shadow_reference import ShadowRegister,decode
OTP=1<<27
def word(value):
    if type(value) is not int or not 0<=value<=0xffffffff:raise ValueError("invalid word")
    return value
class PowerObservation:
    def __init__(self):
        self.request=None;self.status=None;self.shadow=ShadowRegister()
    def observe(self,*,request,status,shadow):
        request=word(request);status=word(status);word(shadow)
        self.request=request;self.status=status;self.shadow.supply_observed_word(shadow)
    def otp_requested(self):return None if self.request is None else bool(self.request&OTP)
    def otp_powered(self):return None if self.status is None else bool(self.status&OTP)
    def info(self,cpu):
        obj=InformationSpace();obj.observe_power(otp=self.otp_powered(),cpu=cpu);return obj
    def reset_unknown(self):
        self.request=self.status=None;self.shadow.invalidate()
