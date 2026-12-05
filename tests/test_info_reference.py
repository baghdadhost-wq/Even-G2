import unittest
from hardware.info_reference import *
class InfoTests(unittest.TestCase):
    def test_exact_bounds(self):
        i=InformationSpace()
        for name,(a,n) in REGIONS.items():
            self.assertEqual(i.locate(a,n),(name,0))
            self.assertEqual(i.locate(a+n-1,1),(name,n-1))
            with self.assertRaises(InfoUnavailable):i.locate(a+n-1,2)
            with self.assertRaises(InfoUnavailable):i.read(a,1)
        for a in (0x42000800,0x42004100,0x42006b00):
            with self.assertRaises(InfoUnavailable):i.locate(a,1)
    def test_power_gates(self):
        i=InformationSpace();a=0x42004000
        i.observe_power(otp=False,cpu=True)
        with self.assertRaisesRegex(InfoUnavailable,"ERR022"):i.read(a,4)
        i.observe_power(otp=True,cpu=False)
        with self.assertRaisesRegex(InfoUnavailable,"power state"):i.read(a,4)
        i.observe_power(otp=True,cpu=True)
        with self.assertRaisesRegex(InfoUnavailable,"no authorized"):i.read(a,4)
        with self.assertRaises(InfoUnavailable):i.write(a,0)
    def test_invalid(self):
        i=InformationSpace()
        with self.assertRaises(ValueError):i.observe_power(otp=1,cpu=True)
        for a,n in ((True,1),(0x42000000,0),(0x42000000,True)):
            with self.assertRaises(InfoUnavailable):i.locate(a,n)
