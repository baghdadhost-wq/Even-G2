import unittest
from hardware.iom_command_reference import decode,status
class IOMCommandTests(unittest.TestCase):
    def test_offsets(self):
        for n in range(6):
            d=decode(7,0x55000000|(2<<20)|(8<<8)|(n<<4)|2,0x11223344,mode="spi")
            self.assertEqual(d["offset"],b"\x11\x22\x33\x44\x55"[5-n:])
            self.assertEqual((d["size"],d["chip_select"],d["operation"]),(8,2,"read"))
    def test_invalid(self):
        for i,w in ((6,0x101),(0,0x103),(0,0x161),(0,0x400101),(0,1)):
            with self.assertRaises(ValueError):decode(i,w,0,mode="spi")
        with self.assertRaises(ValueError):decode(0,0x100101,0,mode="i2c")
    def test_observations(self):
        self.assertEqual(status(0x342),{"state":"active","remaining":3,"command":2})
        self.assertEqual(status(0x80)["state"],"idle")
        with self.assertRaises(ValueError):status(0)
