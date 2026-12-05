import unittest
from stock_boundary_regression import assess
class StockBoundaryTests(unittest.TestCase):
    def row(self):return {"role":"boot","pc":"0x0042174e","address":"0x400201bc","operation":"read","width_bytes":4,"status":"stopped_at_unsupported_mmio","firmware_boot":False,"physical_parity":False,"pincfg_writes":59,"output_writes":12}
    def test_valid(self):self.assertEqual(assess([self.row()],"boot")["address"],"0x400201bc")
    def test_changed(self):
        for k,v in (("address","0x400201c0"),("firmware_boot",True),("output_writes",13)):
            r=self.row();r[k]=v
            with self.assertRaises(ValueError):assess([r],"boot")
    def test_duplicate(self):
        with self.assertRaises(ValueError):assess([self.row(),self.row()],"boot")
