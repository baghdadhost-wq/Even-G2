import unittest
from hardware.gpio_input_reference import ConfiguredInputs,RD
from hardware.pincfg_reference import BASE
from hardware.gpio import UnknownInput
class ConfiguredInputTests(unittest.TestCase):
    def test_read_known(self):
        p=ConfiguredInputs();p.config.key.write(0x73)
        for i in range(32):
            p.config.write(BASE+4*i,0x13)
            p.drive(i,i%2==0)
        self.assertEqual(p.read(RD),0x55555555)
        p.drive(0,None)
        with self.assertRaises(UnknownInput):p.read(RD)
        p.config.write(BASE,0x33)
        self.assertEqual(p.read(RD),0x55555554)
    def test_unknown_and_disabled(self):
        p=ConfiguredInputs()
        with self.assertRaises(UnknownInput):p.read(RD)
        p.config.key.write(0x73)
        for i in range(32):p.config.write(BASE+4*i,0x23)
        self.assertEqual(p.read(RD),0)
        p.config.write(BASE,0x14);p.drive(0,True)
        with self.assertRaises(UnknownInput):p.read(RD)
        p.reset()
        with self.assertRaises(UnknownInput):p.read(RD)
    def test_bounds(self):
        p=ConfiguredInputs()
        for a in (RD-4,RD+1,RD+28):
            with self.assertRaises(UnknownInput):p.read(a)
        for pin,val in ((224,True),(-1,False),(0,1)):
            with self.assertRaises(UnknownInput):p.drive(pin,val)
