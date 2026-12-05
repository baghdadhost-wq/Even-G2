import unittest
from hardware.reset_reference import Level,effects,PendingPOR
class ResetReferenceTests(unittest.TestCase):
    def test_reset_domains(self):
        self.assertEqual([(e.core_gpio_peripherals,e.debug,e.clockgen_partial_info_reload,e.rtc_stimer)
            for e in map(effects,Level)],[(True,False,False,False),(True,True,False,False),
            (True,True,True,False),(True,True,True,True)])
    def test_clock_exceptions(self):
        for l in Level:
            e=effects(l)
            self.assertEqual(e.cpu_clock_hz,96_000_000 if l is Level.POR else None)
            self.assertEqual(e.full_clockgen,l is Level.POA)
            self.assertEqual(e.delay_us,500 if l is Level.POR else None)
    def test_por_deadline(self):
        p=PendingPOR(100)
        self.assertEqual(p.deadline_us,600)
        self.assertIsNone(p.advance(100))
        self.assertIsNone(p.advance(599))
        self.assertEqual(p.advance(600),effects(Level.POR))
        self.assertIsNone(p.advance(600))
        self.assertIsNone(p.advance(1000))
    def test_invalid_time(self):
        for x in (-1,True,1.5):
            with self.assertRaises(ValueError):PendingPOR(x)
        p=PendingPOR(10)
        p.advance(20)
        for x in (19,True,20.1):
            with self.assertRaises(ValueError):p.advance(x)
    def test_unknown_level(self):
        with self.assertRaises(ValueError):effects("POR")
