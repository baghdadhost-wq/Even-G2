import unittest
from hardware.blec_pin_reference import *
class BLEPinTests(unittest.TestCase):
    def test_reserved(self):
        self.assertEqual(classify(15),"internal_reserved")
        self.assertEqual(classify(136),"internal_reserved")
        self.assertEqual(classify(93),"ble_enable")
        for pin in (15,136,93,0):
            with self.assertRaises(UnknownPin):allow_general_external_use(pin)
    def test_no_invented_ready(self):
        b=BLEEnableObservation()
        self.assertEqual(b.state,"unknown")
        b.observe(False);self.assertEqual(b.state,"not_operational")
        b.observe(True);self.assertEqual(b.state,"initialization_requested_readiness_unknown")
        with self.assertRaises(ValueError):b.observe(1)
    def test_unknown(self):
        self.assertEqual(classify(156),"unknown")
        with self.assertRaises(UnknownPin):classify(224)
