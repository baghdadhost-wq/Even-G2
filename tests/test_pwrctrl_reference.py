import copy
import unittest
from hardware.pwrctrl_reference import REFERENCE,reset_word
from stock_stop import classify
class PowerReferenceTests(unittest.TestCase):
    def test_reset_bits(self):
        word=reset_word()
        self.assertEqual(word,0x20000009)
        self.assertEqual(word&3,1)
        self.assertEqual((word>>2)&1,0)
        self.assertEqual((word>>3)&3,1)
    def test_invalid_reference(self):
        r=copy.deepcopy(REFERENCE)
        r["register"]["fields"][1]["lsb"]=0
        with self.assertRaises(ValueError):reset_word(r)
    def test_snapshot_evidence(self):
        stop="G2_FIRST_UNSUPPORTED pc=0041d1d6 address=40021004 operation=write width=4\nThis machine has aborted."
        marker="G2_REFERENCE_RESET_READ address=40021000 value=20000009\n"
        self.assertTrue(classify(marker+stop,"boot",True)["reference_reset_snapshot"])
        for log in (stop,marker+marker+stop,marker.replace("20000009","2000000D")+stop):
            with self.assertRaises(ValueError):classify(log,"boot",True)
        with self.assertRaises(ValueError):classify(marker+stop,"boot")
