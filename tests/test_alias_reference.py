import unittest
from hardware.alias_reference import *
class AliasTests(unittest.TestCase):
    def test_shared(self):
        q=AliasRAM()
        ctx=dict(tz_enabled=True,secure=True)
        for a,b,n in ALIASES:
            for off in (0,n-4):
                q.write_context(a+off,b"1234",**ctx)
                self.assertEqual(q.read(b+off,4),b"1234")
                q.write(b+off,b"5678")
                self.assertEqual(q.read_context(a+off,4,**ctx),b"5678")
        self.assertEqual(sum(len(d) for _,d in q.regions),0x3c0000)
    def test_security(self):
        for a,_,_ in ALIASES:
            for tz,secure in ((True,False),(None,True),(False,None)):
                with self.assertRaises(ValueError):canonical(a,4,tz_enabled=tz,secure=secure)
    def test_bounds(self):
        q=AliasRAM()
        for a,b,n in ALIASES:
            with self.assertRaises(ValueError):q.read_context(a+n-2,4,tz_enabled=True,secure=True)
            with self.assertRaises(ValueError):q.read_context(a+n,1,tz_enabled=True,secure=True)
