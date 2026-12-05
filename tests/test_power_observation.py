import unittest
from hardware.power_observation import PowerObservation,OTP
from hardware.shadow_reference import UnknownShadow
from hardware.info_reference import InfoUnavailable
class PowerTests(unittest.TestCase):
    def test_no_ack_inference(self):
        p=PowerObservation();self.assertIsNone(p.otp_powered())
        p.observe(request=OTP,status=0,shadow=2)
        self.assertTrue(p.otp_requested());self.assertFalse(p.otp_powered())
        with self.assertRaisesRegex(InfoUnavailable,"ERR022"):p.info(True).read(0x42004000,4)
        p.observe(request=0,status=OTP,shadow=2)
        self.assertFalse(p.otp_requested());self.assertTrue(p.otp_powered())
        with self.assertRaisesRegex(InfoUnavailable,"no authorized"):p.info(True).read(0x42004000,4)
    def test_reset_unknown(self):
        p=PowerObservation();p.observe(request=OTP,status=OTP,shadow=2);p.reset_unknown()
        self.assertIsNone(p.otp_requested());self.assertIsNone(p.otp_powered())
        with self.assertRaises(UnknownShadow):p.shadow.read()
    def test_atomic_validation(self):
        p=PowerObservation();p.observe(request=0,status=0,shadow=2)
        with self.assertRaises(ValueError):p.observe(request=OTP,status=OTP,shadow=-1)
        self.assertFalse(p.otp_requested());self.assertFalse(p.otp_powered())
