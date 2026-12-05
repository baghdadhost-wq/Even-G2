import unittest
from stock_stop import board,classify
from emulator import render_probe_board
class StockStopTests(unittest.TestCase):
    def test_board_no_extra_ram(self):
        s=board()
        self.assertIn("bootimage: Memory.MappedMemory @ sysbus 0x410000",s)
        self.assertIn("mainimage: Memory.MappedMemory @ sysbus 0x438000",s)
        for part in ("size: 0x40000","size: 0x80000","size: 0x300000","PerformanceInMips: 10"):
            self.assertIn(part,s)
        self.assertNotIn("testcode:",s)
    def test_requires_abort(self):
        log="G2_FIRST_UNSUPPORTED pc=432cb2 address=40004044 operation=read width=4"
        with self.assertRaises(ValueError):classify(log,"boot")
        log+="\nThis machine has aborted."
        self.assertEqual(classify(log,"boot")["address"],"0x40004044")
        with self.assertRaises(ValueError):classify("ReadDoubleWord from non existing peripheral\n"+log,"boot")
        with self.assertRaises(ValueError):classify(log+"\nOutOfMemoryException","boot")
