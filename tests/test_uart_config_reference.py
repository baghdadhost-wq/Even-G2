import unittest
from fractions import Fraction
from hardware.uart_config_reference import *
class UARTConfigTests(unittest.TestCase):
    def test_line(self):
        self.assertEqual(line_control(0x70),{"bits":8,"stop":1,"fifo":True,"parity":"none"})
        for val,parity in ((2,"odd"),(6,"even"),(130,"mark"),(134,"space"),(128,"none")):self.assertEqual(line_control(val)["parity"],parity)
        self.assertEqual(line_control(8)["stop"],2)
    def test_divisor(self):
        self.assertEqual(divisor(26,3),Fraction(1667,64))
        for a,b in ((0,1),(65536,0),(1,64),(True,0)):
            with self.assertRaises(ValueError):divisor(a,b)
    def test_reserved(self):
        for n in (1,256,-1,True):
            with self.assertRaises(ValueError):line_control(n)
