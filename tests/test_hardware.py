import unittest
from hardware.audit import parse,compare,blob
from hardware.gpio import BASE,MASK,GPIOInputBanks,UnknownInput
class AuditTests(unittest.TestCase):
    def test_blob(self): self.assertEqual(blob(b""),"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")
    def test_different_models(self):
        a=b"cpu: CPU.CortexM\n    pc: 1\nboot: Memory.MappedMemory\n"
        b=b"cpu: CPU.CortexM\n    pc: 2\n"
        r=compare(a,b)
        self.assertEqual(r["changed"],["cpu"]); self.assertEqual(r["stock_only"],["boot"])
        self.assertFalse(r["shared_hardware_qualified"])
    def test_even_equal_not_qualified(self):
        self.assertFalse(compare(b"a: X",b"a: X")["shared_hardware_qualified"])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): parse(b"a: X\na: Y")
class GPIOTests(unittest.TestCase):
    def test_unknown_and_partial(self):
        g=GPIOInputBanks()
        for i in range(5):
            with self.assertRaises(UnknownInput): g.read(BASE+4*i)
        g.drive(4,1<<28,1<<28)
        with self.assertRaises(UnknownInput): g.read(BASE+16)
    def test_full_banks_independent_repeat(self):
        g=GPIOInputBanks()
        for i in range(5): g.drive(i,1<<i,MASK)
        for j in range(100):
            for i in range(5): self.assertEqual(g.read(BASE+4*i),1<<i)
        g.drive(4,0,MASK)
        self.assertEqual(g.read(BASE+16),0)
        self.assertEqual(g.read(BASE),1)
    def test_reset(self):
        g=GPIOInputBanks();g.drive(4,0,MASK);g.reset()
        with self.assertRaises(UnknownInput):g.read(BASE+16)
    def test_invalid(self):
        g=GPIOInputBanks()
        for a,w in [(BASE-4,4),(BASE+20,4),(BASE+1,4),(BASE,1)]:
            with self.assertRaises(UnknownInput):g.read(a,w)
        with self.assertRaises(UnknownInput):g.write(BASE,0)
        with self.assertRaises(ValueError):g.drive(0,1,0)
