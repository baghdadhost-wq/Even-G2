import unittest
from hardware.padkey_reference import PadKey
from stock_stop import classify
class PadKeyTests(unittest.TestCase):
    def test_key(self):
        p=PadKey()
        self.assertEqual(p.read(),0);self.assertFalse(p.unlocked)
        p.write(0x73);self.assertTrue(p.unlocked);self.assertEqual(p.read(),0x73)
        p.write(0);self.assertFalse(p.unlocked)
        p.write(0x73);p.reset();self.assertFalse(p.unlocked)
        for bad in (1,0x173,-1,True):
            with self.assertRaises(ValueError):p.write(bad)
        self.assertEqual(p.read(),0)
    def test_evidence(self):
        pre="G2_REFERENCE_RESET_READ address=40021000 value=20000009\n"
        unlock="G2_PADKEY_WRITE value=00000073\n"
        stop="G2_FIRST_UNSUPPORTED pc=0041d998 address=40010000 operation=write width=4\nThis machine has aborted."
        self.assertTrue(classify(pre+unlock+stop,"boot",True,True)["padkey_reference"])
        for log in (pre+stop,pre+unlock+unlock+stop,pre+unlock.replace("73","00")+stop):
            with self.assertRaises(ValueError):classify(log,"boot",True,True)
        with self.assertRaises(ValueError):classify(pre+unlock+stop,"boot",True)
