import unittest
from hardware.shadow_reference import ShadowRegister,UnknownShadow,decode,RESET_REFERENCE,ADDRESS
class ShadowTests(unittest.TestCase):
    def test_unknown_is_not_reset(self):
        r=ShadowRegister()
        with self.assertRaises(UnknownShadow):r.read()
        self.assertFalse(decode(RESET_REFERENCE).valid)
    def test_observed_word(self):
        r=ShadowRegister();r.supply_observed_word(0x1cdb)
        s=decode(r.read())
        self.assertTrue(s.valid and s.otp_ready and s.info0_otp and s.info1_otp)
        self.assertEqual(s.faults,57)
        with self.assertRaises(UnknownShadow):r.write(ADDRESS,1)
        r.invalidate()
        with self.assertRaises(UnknownShadow):r.read()
    def test_bad_inputs(self):
        r=ShadowRegister();r.supply_observed_word(0)
        for v in (-1,1<<32,True):
            with self.assertRaises(ValueError):r.supply_observed_word(v)
        for a,w in ((ADDRESS+4,4),(ADDRESS,1)):
            with self.assertRaises(UnknownShadow):r.read(a,w)
