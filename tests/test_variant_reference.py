import unittest
from hardware.variant_reference import *
class VariantTests(unittest.TestCase):
    def test_iom(self):
        self.assertEqual(IOM_INDICES,(0,1,2,3,4,5,7))
        for i in IOM_INDICES:
            self.assertEqual(locate(0x40050000+0x1000*i),(f"IOM{i}",0))
            self.assertEqual(irq(f"IOM{i}"),6+i)
        with self.assertRaises(UnqualifiedPeripheral):locate(0x40056000)
        with self.assertRaises(UnqualifiedPeripheral):irq("IOM6")
        with self.assertRaises(UnqualifiedPeripheral):validate_mapping("IOM6",0x40056000,4096,12)
    def test_display_and_serial(self):
        self.assertEqual(locate(0x4009fffc),("GPU",0xfffc))
        self.assertEqual(locate(0x400a0000),("DISPLAY",0))
        self.assertEqual(locate(0x400a8000),("DISPLAY_PHY",0))
        self.assertEqual(irq("UART2"),17)
        self.assertTrue(validate_mapping("MSPI1",0x40061000,1024,21))
        for a in (0x40062000,0x40060400,0x400b0000):
            with self.assertRaises(UnqualifiedPeripheral):locate(a)
    def test_timer_routes(self):
        self.assertEqual([irq(f"STIMER_COMPARE{i}") for i in range(8)],list(range(32,40)))
        self.assertEqual(irq("STIMER_CAPTURE_OVERFLOW"),40)
        with self.assertRaises(UnqualifiedPeripheral):validate_mapping("GPU",0x40090000,0x10000,29)
