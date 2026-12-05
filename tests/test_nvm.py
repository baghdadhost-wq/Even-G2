import hashlib
from pathlib import Path
import struct
import unittest
from hardware.nvm import APP_START, APP_END, BOOT_BOUNDARY, ROOT, REFERENCE, ImageView, UnavailableBytes, validate_bytes,external
class NvmTests(unittest.TestCase):
    def test_reference_capacity(self):
        n=REFERENCE["nvm"]
        self.assertEqual(n["end_exclusive"]-n["start"],4*1024*1024)
        self.assertEqual(n["secure_reserved_end"],APP_START)
        self.assertEqual(n["boot_rom_bytes"],128*1024)
        self.assertFalse(REFERENCE["reset"]["implemented"])
    def test_read_only_sparse(self):
        v=ImageView([(APP_START,b"abc"),(BOOT_BOUNDARY,b"def")])
        self.assertEqual(v.read(APP_START+1,2),b"bc")
        for a,n in [(APP_START-1,1),(APP_START+2,2),(BOOT_BOUNDARY+3,1),(0x02000000,1)]:
            with self.assertRaises(UnavailableBytes):v.read(a,n)
        with self.assertRaises(UnavailableBytes):v.write(APP_START,b"x")
    def test_reject_overlap_and_extra_space(self):
        for seg in [[(APP_START-1,b"x")],[(APP_END-1,b"xx")],[(APP_START,b"ab"),(APP_START+1,b"c")]]:
            with self.assertRaises(ValueError):ImageView(seg)
    def test_exact_image_identity(self):
        data=struct.pack("<II",0x2007fb00,APP_START+9)+b"\xfe\xe7"
        spec={"address":APP_START,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"sp":0x2007fb00,"reset":APP_START+9}
        self.assertEqual(validate_bytes(data,spec,BOOT_BOUNDARY),data)
        for bad in (data[:-1],data[:-1]+b"x",data+b"x"):
            with self.assertRaises(ValueError):validate_bytes(bad,spec,BOOT_BOUNDARY)
        with self.assertRaises(ValueError):validate_bytes(data,spec,APP_START+8)
        with self.assertRaises(ValueError):validate_bytes(data,dict(spec,reset=APP_START+8),BOOT_BOUNDARY)
    def test_repo_inputs_rejected(self):
        with self.assertRaises(ValueError):external(ROOT/"firmware.bin")
    def test_stock_reference_partitions(self):
        s=REFERENCE["stock_reference"]
        self.assertLessEqual(s["boot"]["address"]+s["boot"]["bytes"],BOOT_BOUNDARY)
        self.assertLessEqual(s["main"]["address"]+s["main"]["bytes"],APP_END)
