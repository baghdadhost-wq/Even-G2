import hashlib
from types import SimpleNamespace as C
import unittest
from hardware.components import REFERENCE,inventory
class ComponentTests(unittest.TestCase):
    def test_pins(self):
        self.assertEqual(len(REFERENCE["components"]),6)
        self.assertEqual({c["type_id"] for c in REFERENCE["components"]},{0,1,3,4,5,6})
    def test_checks(self):
        c=C(name="synthetic",type_id=3,payload=b"abc")
        pins={"components":[{"name":c.name,"type_id":3,"bytes":3,"sha256":hashlib.sha256(c.payload).hexdigest()}]}
        self.assertEqual(inventory([c],pins),["synthetic"])
        for bad in ([],[c,c],[C(name=c.name,type_id=4,payload=b"abc")],
                    [C(name=c.name,type_id=3,payload=b"abd")],
                    [C(name="other",type_id=3,payload=b"abc")]):
            with self.assertRaises(ValueError):inventory(bad,pins)
