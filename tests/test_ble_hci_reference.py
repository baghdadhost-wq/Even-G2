import unittest
from hardware.ble_hci_reference import *
class HCITests(unittest.TestCase):
    def test_observed_ready(self):
        q=HCIObservation()
        with self.assertRaises(ValueError):q.require_transfer()
        q.observe("active_rc",None)
        with self.assertRaises(ValueError):q.require_transfer()
        q.observe("active_rc",True);self.assertTrue(q.require_transfer())
    def test_sleep(self):
        q=HCIObservation();q.observe("active_xtal",True)
        for m in ("sleep","deep_sleep","chip_disable","off"):
            with self.assertRaises(ValueError):q.observe(m,True)
            q.observe(m,False)
            with self.assertRaises(ValueError):q.require_transfer()
    def test_no_auto_ready(self):
        q=HCIObservation();q.observe("sleep",False);q.observe("active_rc",False)
        with self.assertRaises(ValueError):q.require_transfer()
        with self.assertRaises(ValueError):q.observe("unknown",True)
