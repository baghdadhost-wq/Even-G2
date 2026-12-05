import unittest
from hardware.mram_request_reference import request
class MRAMRequestTests(unittest.TestCase):
    def test_offsets(self):
        self.assertEqual(request(0x410000,1),(0x4000,1))
        self.assertEqual(request(0x7ffff0,4,wide=True),(0xffffc,4))
    def test_alignment(self):
        for a,n in ((0x410004,4),(0x410000,3)):
            with self.assertRaises(ValueError):request(a,n,wide=True)
        with self.assertRaises(ValueError):request(0x410001,1)
    def test_bounds(self):
        for a,n in ((0x400000,1),(0x7ffffc,2),(0x410000,0),(0x410000,True)):
            with self.assertRaises(ValueError):request(a,n)
