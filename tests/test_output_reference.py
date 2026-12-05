import unittest
from hardware.output_reference import Output,REGS,decode
from hardware.pincfg_reference import BASE
from stock_stop import classify
class OutputTests(unittest.TestCase):
    def test_latch(self):
        p=Output();p.config.key.write(0x73)
        p.config.write(BASE+4,0x103)
        p.config.write(BASE+8,0x303)
        p.write(REGS["WTS"],7)
        self.assertEqual(p.read(REGS["WT"]),2)
        p.write(REGS["ENS"],4);p.write(REGS["WTS"],4)
        self.assertEqual(p.read(REGS["WT"]),6)
        p.write(REGS["WTC"],0);self.assertEqual(p.read(REGS["WT"]),6)
        p.write(REGS["WTC"],2);self.assertEqual(p.read(REGS["WT"]),4)
        p.write(REGS["ENC"],4);p.write(REGS["WTC"],4)
        self.assertEqual(p.read(REGS["WT"]),4)
        self.assertEqual(p.read(REGS["EN"]),0)
        self.assertEqual(p.read(REGS["WT"]+4),0)
        p.reset();self.assertEqual(p.read(REGS["WT"]),0)
    def test_unsupported(self):
        p=Output();p.config.key.write(0x73)
        for cfg in (0x203,0x104,0x08000103):
            p.config.write(BASE+4,cfg)
            with self.assertRaises(ValueError):p.write(REGS["WTC"],2)
        for addr in (REGS["WT"]+1,REGS["ENC"]+28,True):
            with self.assertRaises(ValueError):decode(addr)
        with self.assertRaises(ValueError):p.read(REGS["WTC"])
        with self.assertRaises(ValueError):p.write(REGS["WT"],0)
    def test_trace(self):
        pre="G2_REFERENCE_RESET_READ address=40021000 value=20000009\nG2_PADKEY_WRITE value=00000073\nG2_PINCFG_WRITE pin=1\n"
        output="G2_OUTPUT_WRITE reg=2 bank=0\n"
        stop="G2_FIRST_UNSUPPORTED pc=0041d9da address=40010490 operation=write width=4\nThis machine has aborted."
        self.assertEqual(classify(pre+output+stop,"boot",True,True,True,True)["output_writes"],1)
        for bad in ("",output.replace("bank=0","bank=7"),output.replace("reg=2","reg=0")):
            with self.assertRaises(ValueError):classify(pre+bad+stop,"boot",True,True,True,True)
        with self.assertRaises(ValueError):classify(pre+output+stop,"boot",True,True,True)
