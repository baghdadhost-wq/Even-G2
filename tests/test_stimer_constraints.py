import unittest
from hardware.stimer_constraints import *
class ConstraintsTests(unittest.TestCase):
    def test_minimum_and_spacing(self):
        t=CompareConstraints()
        for delta in (0,3,True):
            with self.assertRaises(TimingUnknown):t.program(0,delta)
        with self.assertRaises(TimingUnknown):t.program(0,5,config_change=True)
        t.program(0,6,config_change=True)
        self.assertFalse(t.read_ready(0));t.advance(1)
        with self.assertRaises(TimingUnknown):t.program(1,4)
        t.advance(1);t.program(1,4);self.assertFalse(t.read_ready(0))
        t.advance(1);self.assertTrue(t.read_ready(0));self.assertFalse(t.read_ready(1))
        self.assertEqual(t.irq_delay_edges(),1)
    def test_config_settle(self):
        t=CompareConstraints();t.config();self.assertFalse(t.config_settled())
        t.advance(1);self.assertFalse(t.config_settled())
        t.advance(1);self.assertTrue(t.config_settled())
    def test_retention(self):
        for l in Level:self.assertEqual(counter_after_reset(42,l),0 if l==Level.POA else 42)
