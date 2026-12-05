import unittest
from hardware.pincfg_reference import PinConfig,BASE,COUNT,MASK
from stock_stop import classify
class PinConfigTests(unittest.TestCase):
    def test_reset_and_bounds(self):
        p=PinConfig()
        self.assertEqual(COUNT,224)
        for i in range(COUNT):self.assertEqual(p.read(BASE+4*i),0 if i in (20,21) else 3)
        for a in (BASE-4,BASE+1,BASE+4*COUNT,True):
            with self.assertRaises(ValueError):p.read(a)
    def test_lock_and_isolation(self):
        p=PinConfig()
        with self.assertRaises(ValueError):p.write(BASE+4,0x13)
        p.key.write(0x73);p.write(BASE+4,0x13)
        self.assertEqual(p.read(BASE+4),0x13);self.assertEqual(p.read(BASE),3)
        for value in (-1,True,0x80000000,0x01000000):
            with self.assertRaises(ValueError):p.write(BASE+4,value)
        p.key.write(0)
        with self.assertRaises(ValueError):p.write(BASE+4,0)
        p.reset();self.assertEqual(p.read(BASE+4),3);self.assertFalse(p.key.unlocked)
    def test_trace(self):
        pre="G2_REFERENCE_RESET_READ address=40021000 value=20000009\n"
        unlock="G2_PADKEY_WRITE value=00000073\n"
        lock="G2_PADKEY_WRITE value=00000000\n"
        pin="G2_PINCFG_WRITE pin=1\n"
        stop="G2_FIRST_UNSUPPORTED pc=0041d99a address=40010404 operation=read width=4\nThis machine has aborted."
        result=classify(pre+unlock+pin+lock+stop,"boot",True,True,True)
        self.assertEqual(result["pincfg_writes"],1)
        for log in (pre+pin+stop,pre+unlock+lock+pin+stop,pre+unlock+stop,pre+unlock+pin.replace("pin=1","pin=224")+stop):
            with self.assertRaises(ValueError):classify(log,"boot",True,True,True)
        with self.assertRaises(ValueError):classify(pre+unlock+pin+stop,"boot",True,True)
