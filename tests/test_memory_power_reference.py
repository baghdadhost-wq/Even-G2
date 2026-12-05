import unittest
from hardware.memory_power_reference import *
class PowerTests(unittest.TestCase):
    def test_independent_status(self):
        self.assertFalse(settled(0x3f,None));self.assertFalse(settled(0x3f,7))
        self.assertTrue(settled(0x3f,0xdf))
        self.assertEqual(decode_request(3)["tcm"],(131072,262144))
    def test_invalid(self):
        for w in (2,16,64,True):
            with self.assertRaises(ValueError):decode_request(w)
        with self.assertRaises(ValueError):decode_status(32)
    def test_retention(self):
        self.assertEqual(retention(2,dma_tcm=True),{"tcm_retained_if_enabled":True,"nvm_power_down_requested":True})
        with self.assertRaises(ValueError):retention(1,dma_tcm=True)
        self.assertFalse(retention(1,dma_tcm=False)["tcm_retained_if_enabled"])
