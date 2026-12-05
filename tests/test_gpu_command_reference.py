import unittest
from hardware.gpu_command_reference import *
class GPUCommandTests(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(command_span(0x20000000,4,(0x20000000,0x20000010)),(0x20000000,0x20000010))
    def test_reject(self):
        for a,n in ((0x20000002,1),(0x20000000,0),(0x20000000,5),(True,1),(0xfffffffc,2)):
            with self.assertRaises(ValueError):command_span(a,n,(0x20000000,0x20000010))
    def test_draw(self):
        self.assertEqual([classify_draw(i) for i in range(3)],["pixel","line","rectangle"])
        for i in (3,4,5,8,True):
            with self.assertRaises(ValueError):classify_draw(i)
