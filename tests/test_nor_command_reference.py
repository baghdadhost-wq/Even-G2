import unittest
from hardware.nor_command_reference import NorCommands
from hardware.nor_window_reference import NorWindow
class CommandTests(unittest.TestCase):
    def make(self):return NorCommands(NorWindow(0x1000,8192,256,4096,b"\xff"*8192),status_base=0x40)
    def test_program(self):
        c=self.make()
        c.transfer(b"\xb7");c.transfer(b"\x06")
        self.assertEqual(c.transfer(b"\x05",1),b"\x42")
        c.transfer(b"\x02\x00\x00\x10\xff\x12\x34")
        self.assertEqual(c.transfer(b"\x05",1),b"\x43")
        self.assertEqual(c.window.read(0x10ff,1),b"\xff")
        c.observe_completion();self.assertEqual(c.transfer(b"\x05",1),b"\x40")
        self.assertEqual(c.window.read(0x10ff,1),b"\x12");self.assertEqual(c.window.read(0x1000,1),b"\x34")
    def test_erase_reset(self):
        c=self.make();c.transfer(b"\xb7");c.transfer(b"\x06")
        c.transfer(b"\x02\x00\x00\x10\x00\x00");c.observe_completion()
        c.transfer(b"\x06");c.transfer(b"\x20\x00\x00\x10\x00");c.reset()
        self.assertEqual(c.window.read(0x1000,1),b"\x00")
        self.assertFalse(c.four);self.assertEqual(c.transfer(b"\x05",1),b"\x40")
        c.transfer(b"\xb7");c.transfer(b"\x06");c.transfer(b"\x20\x00\x00\x10\x00");c.observe_completion()
        self.assertEqual(c.window.read(0x1000,1),b"\xff")
    def test_reject(self):
        c=self.make()
        for frame in (b"\x9f",b"\x02\x00\x00\x10\x00\x00",b"\x06\x00"):
            with self.assertRaises(ValueError):c.transfer(frame)
        c.transfer(b"\xb7")
        with self.assertRaises(ValueError):c.transfer(b"\x20\x00\x00\x10\x00")
        c.transfer(b"\x06");c.transfer(b"\x20\x00\x00\x10\x00")
        with self.assertRaises(ValueError):c.transfer(b"\x06")
