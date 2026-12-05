import unittest
from hardware.uart_mmio_reference import *
class UARTMMIOTests(unittest.TestCase):
    def test_flags(self):
        q=UARTMMIO(0)
        with self.assertRaises(FIFOUnavailable):q.read(FR)
        q.observe_lines(0,False);self.assertEqual(q.read(FR),0x90)
        q.write(DR,0x41);self.assertEqual(q.read(FR),0x18)
        q.supply_rx(0x941);self.assertEqual(q.read(FR),8)
        self.assertEqual(q.read(DR),0x941);self.assertEqual(q.take_tx(),0x41)
        q.observe_lines(1,True);self.assertEqual(q.read(FR),0x199)
    def test_full(self):
        q=UARTMMIO(3);q.observe_lines(0,False)
        for i in range(32):q.write(DR,i);q.supply_rx(i)
        self.assertEqual(q.read(FR),0x68)
        with self.assertRaises(FIFOUnavailable):q.write(DR,1)
        self.assertEqual(q.read(DR),0);self.assertEqual(q.take_tx(),0)
        self.assertEqual(q.read(FR),8)
    def test_reject(self):
        q=UARTMMIO(1)
        for a in (4,0x2c,0x400,True):
            with self.assertRaises(FIFOUnavailable):q.read(a)
            with self.assertRaises(FIFOUnavailable):q.write(a,0)
        with self.assertRaises(FIFOUnavailable):q.read(DR)
