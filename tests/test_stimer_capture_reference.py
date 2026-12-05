import unittest
from hardware.stimer_capture_reference import Capture
class CaptureTests(unittest.TestCase):
    def test_edges(self):
        c=Capture();c.configure(0,0x207);c.configure(3,0x307)
        c.observe(7,False,10);self.assertEqual(c.status,0)
        c.observe(7,True,11);self.assertEqual((c.read(0),c.status),(11,512))
        c.observe(7,False,12);self.assertEqual((c.read(3),c.status),(12,4608))
    def test_disabled_and_other_pin(self):
        c=Capture();c.configure(0,7);c.configure(1,0x208)
        c.observe(7,False,0);c.observe(7,True,1)
        self.assertEqual(c.status,0)
        with self.assertRaises(ValueError):c.read(0)
    def test_repeated_and_invalid(self):
        c=Capture();c.configure(2,0x201)
        for level,n in ((False,0),(True,0xffffffff),(True,0)):c.observe(1,level,n)
        self.assertEqual(c.read(2),0xffffffff)
        with self.assertRaises(ValueError):c.configure(4,0)
        with self.assertRaises(ValueError):c.observe(1,True,-1)
