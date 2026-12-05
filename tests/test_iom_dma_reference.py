import unittest
from hardware.iom_dma_reference import *
class IOMDMATests(unittest.TestCase):
    def test_descriptor(self):
        for i in (0,1,2,3,4,5,7):
            self.assertEqual(descriptor(i,3,4095,0x10000001),{"direction":"M2P","enabled":True,"count":4095,"raw_address":0x10000001})
        self.assertEqual(descriptor(0,0,1,0)["direction"],"P2M")
    def test_reject(self):
        for args in ((6,1,1,0),(0,4,1,0),(0,1,4096,0),(0,1,0,0),(0,1,1,0x20000000)):
            with self.assertRaises(ValueError):descriptor(*args)
    def test_explicit_progress(self):
        self.assertEqual(observe_remaining(10,7,3),3)
        self.assertEqual(observe_remaining(10,3,0),0)
        with self.assertRaises(ValueError):observe_remaining(10,3,4)
