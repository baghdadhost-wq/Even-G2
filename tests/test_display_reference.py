import unittest
from hardware.display_reference import *
REGIONS={"sysram":(0x20080000,0x300000),"mram":(0x410000,0x3f0000)}
class DisplayTests(unittest.TestCase):
    def test_reference_geometry(self):
        # Optical 640x350 is not a claim of the actual stored frame layout.
        l=Layer("sysram",0x20080000,640,352,640,"Grayscale")
        self.assertEqual(validate([l],REGIONS),[225280])
        with self.assertRaisesRegex(UnqualifiedDisplay,"ERR039"):validate([Layer("sysram",0x20080000,640,350,640,"Grayscale")],REGIONS)
    def test_bounds(self):
        for l in (Layer("sysram",0x2037fffc,4,4,4,"Grayscale"),Layer("sysram",0x20080000,4,4,3,"Grayscale"),Layer("unknown",0,4,4,4,"Grayscale")):
            with self.assertRaises(UnqualifiedDisplay):validate([l],REGIONS)
    def test_mram_mix_and_layer_limit(self):
        a=Layer("sysram",0x20080000,4,4,8,"RGB565")
        b=Layer("mram",0x410000,4,4,8,"RGB565")
        self.assertEqual(validate([a]*4,REGIONS),[32]*4)
        with self.assertRaisesRegex(UnqualifiedDisplay,"ERR002"):validate([a,b],REGIONS)
        with self.assertRaises(UnqualifiedDisplay):validate([a]*5,REGIONS)
