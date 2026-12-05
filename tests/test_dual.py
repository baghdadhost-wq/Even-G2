import struct
import unittest
from dual_probe import payload,script,check
from emulator import program
class DualTests(unittest.TestCase):
    def test_only_fixture_moves_differ(self):
        a,b=payload(42),payload(84)
        self.assertEqual(a,program())
        for i in range(6): self.assertEqual(struct.unpack_from("<H",b,10+6*i)[0],0x2054+i)
        self.assertEqual([i for i in range(len(a)) if a[i]!=b[i]],[10+6*i for i in range(6)])
    def test_independent_monitor_selection(self):
        s=script()
        self.assertEqual(s.count("machine LoadPlatformDescription"),2)
        self.assertEqual(s.count("sysbus ReadDoubleWord"),16)
        self.assertIn('mach set "g2-left"',s); self.assertIn('mach set "g2-right"',s)
    def test_shared_data_rejected(self):
        a=list(range(42,48))+[0,0];b=list(range(84,90))+[0,0]
        f=lambda values:"\n".join(map(hex,values))
        check(f(a+b))
        for bad in (a+a,b+b,b+a,a+b[:-1]+[1]):
            with self.assertRaises(ValueError): check(f(bad))
