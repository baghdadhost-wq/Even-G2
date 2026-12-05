import unittest
from hardware.nor_window_reference import NorWindow
class NorTests(unittest.TestCase):
    def make(self,initial=b"\xff"*8192):return NorWindow(0x1000,8192,256,4096,initial)
    def test_page_and_bits(self):
        n=self.make();n.enable_write();n.program(0x10ff,b"\x12\x34\x56")
        self.assertEqual(n.read(0x1000,2),b"\xff\xff")
        n.observe_completion();self.assertEqual(n.read(0x1000,2),b"\x34\x56");self.assertEqual(n.read(0x10ff,1),b"\x12")
        n.enable_write();n.program(0x1000,b"\xff");n.observe_completion();self.assertEqual(n.read(0x1000,1),b"\x34")
    def test_cancel_and_retain(self):
        n=self.make();n.enable_write();n.program(0x1000,b"\x00");n.reset()
        self.assertEqual(n.read(0x1000,1),b"\xff")
        n.enable_write();n.program(0x1000,b"\x00");n.observe_completion();n.reset()
        self.assertEqual(self.make(n.snapshot()).read(0x1000,1),b"\x00")
    def test_erase_and_guards(self):
        n=self.make(b"\x00"*8192)
        with self.assertRaises(ValueError):n.erase(0x1000)
        n.enable_write();n.erase(0x1001)
        with self.assertRaises(ValueError):n.snapshot()
        n.observe_completion();self.assertEqual(n.read(0x1000,4096),b"\xff"*4096);self.assertEqual(n.read(0x2000,4096),b"\x00"*4096)
        with self.assertRaises(ValueError):n.read(0x2fff,2)
        with self.assertRaises(ValueError):NorWindow(0,8192,256,4096,b"")
