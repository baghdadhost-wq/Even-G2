import unittest
from hardware.stimer_compare_reference import CompareTimer
from hardware.stimer_reference import BASE,WORD,FREEZE,UnknownTimer
class CompareTests(unittest.TestCase):
    def test_future_target(self):
        t=CompareTimer();t.write(BASE,3);t.edges(3,100)
        t.write(BASE+0x20,5);self.assertEqual(t.read(BASE+0x20),105)
        t.write(BASE,3|0x100);t.write(BASE+0x100,1)
        t.edges(3,4);self.assertEqual(t.pending_irqs,[])
        t.edges(3,1);self.assertEqual(t.pending_irqs,[32])
        t.write(BASE+0x108,1);t.edges(3,10);self.assertEqual(t.pending_irqs,[])
    def test_wrap_multiple(self):
        t=CompareTimer();t.write(BASE,1);t.edges(1,WORD-2)
        t.write(BASE+0x20,4);t.write(BASE+0x24,5)
        t.write(BASE,1|0x300);t.write(BASE+0x100,0x103)
        t.edges(1,4);self.assertEqual(t.pending_irqs,[32,40])
        t.edges(1,1);self.assertEqual(t.pending_irqs,[32,33,40])
    def test_unknown(self):
        t=CompareTimer()
        for addr,val in ((BASE+0x20,1),(BASE,0x101),(BASE+0x5c,0)):
            with self.assertRaises(UnknownTimer):t.write(addr,val)
        t.write(BASE,3)
        with self.assertRaises(UnknownTimer):t.write(BASE+0x20,0)
        t.write(BASE+0x20,1);t.write(BASE,3|0x100|FREEZE)
        t.edges(3,100);self.assertEqual(t.status,0)
        with self.assertRaises(UnknownTimer):t.read(BASE+0x5c)
