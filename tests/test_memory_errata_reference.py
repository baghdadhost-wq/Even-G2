import unittest
from hardware.memory_errata_reference import *
class ErrataTests(unittest.TestCase):
    def test_dma(self):
        self.assertTrue(dtcm_dma(0x20000ffc,4,powered=True,deep_sleep=False))
        for a,n,p,s in ((0x20000ffc,5,True,False),(0x20000000,4,False,False),(0x20000000,4,True,True),(0x20080000,4,True,False),(0x20000000,4,None,False)):
            with self.assertRaises(ValueError):dtcm_dma(a,n,powered=p,deep_sleep=s)
    def test_concurrent(self):
        self.assertTrue(mram_concurrent(write=True,axi_burst_read=False))
        with self.assertRaises(ValueError):mram_concurrent(write=True,axi_burst_read=True)
        with self.assertRaises(ValueError):mram_concurrent(write=False,axi_burst_read=None)
    def test_reset(self):
        for level in ("POR","POI"):
            with self.assertRaises(ValueError):mram_reset(level,nvm0_on=True,nvm1_on=False)
            self.assertTrue(mram_reset(level,nvm0_on=True,nvm1_on=True))
        with self.assertRaises(ValueError):mram_reset("POR",nvm0_on=True,nvm1_on=None)
