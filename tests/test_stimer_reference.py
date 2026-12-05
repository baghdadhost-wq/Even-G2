import unittest
from hardware.stimer_reference import *
class TimerTests(unittest.TestCase):
    def test_clock_edges(self):
        t=STimer();t.edges(3,10);self.assertEqual(t.read(BASE+4),0)
        t.write(BASE,3);t.edges(1,9);t.edges(3,17);self.assertEqual(t.read(BASE+4),17)
        t.write(BASE,FREEZE|3);t.edges(3,10);self.assertEqual(t.read(BASE+4),17)
        t.write(BASE,CLEAR|3);t.edges(3,10);self.assertEqual(t.read(BASE+4),0)
        t.write(BASE,3);t.edges(3,1);self.assertEqual(t.read(BASE+4),1)
    def test_wrap_and_irq(self):
        t=STimer();t.write(BASE,1);t.edges(1,WORD);t.edges(1,2)
        self.assertEqual(t.read(BASE+4),1);self.assertEqual(t.pending,0)
        t.write(BASE+0x100,0x101);self.assertEqual(t.pending,0x100)
        t.write(BASE+0x10c,1);self.assertEqual(t.pending,0x101)
        t.write(BASE+0x108,0x100);self.assertEqual(t.pending,1)
        t.reset();self.assertEqual(t.pending,0)
    def test_fail_closed(self):
        t=STimer()
        for a in (BASE+0x5c,BASE+0x20,BASE+0x58):
            with self.assertRaises(UnknownTimer):t.read(a)
            with self.assertRaises(UnknownTimer):t.write(a,0)
        for v in (9,1<<8,1<<16,-1,True):
            with self.assertRaises(UnknownTimer):t.write(BASE,v)
        with self.assertRaises(UnknownTimer):t.write(BASE+4,2)
