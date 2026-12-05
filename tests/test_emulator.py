import copy
import struct
import unittest
from emulator import (CANONICAL, CONTRACT, FIXTURE, ReferenceRAM, UnsupportedAccess,
                      validate_contract, inventory, program, probe_targets, verify_output,
                      render_probe_board)

class Tests(unittest.TestCase):
    def test_total_is_reference_only(self):
        self.assertEqual(inventory()["reference_ram_bytes"],3932160)
        self.assertIsNone(inventory()["installed_ram_bytes"])
        self.assertEqual(inventory()["qualification"],"blocked")
    def test_inflation_rejected(self):
        c=copy.deepcopy(CONTRACT); c["memory"]["regions"][2]["bytes"]=8*1024*1024
        with self.assertRaises(ValueError): validate_contract(c)
    def test_clock_override_rejected(self):
        c=copy.deepcopy(CONTRACT); c["soc"]["clock_hz"]=500000000
        with self.assertRaises(ValueError): validate_contract(c)
    def test_boundaries(self):
        ram=ReferenceRAM()
        for i,a in enumerate(probe_targets()):
            ram.write(a,bytes([i+1])*4)
        for i,a in enumerate(probe_targets()):
            self.assertEqual(ram.read(a,4),bytes([i+1])*4)
    def test_reserved_and_mmio_rejected(self):
        ram=ReferenceRAM()
        for a in [0x40000,0x20380000,0x21000000,0x40010414,0x60000000,-1]:
            with self.assertRaises(UnsupportedAccess): ram.read(a,4)
    def test_cross_region_and_empty_rejected(self):
        ram=ReferenceRAM()
        for a,n in [(0x3ffff,2),(0x2007ffff,2),(0,0),(0,-1)]:
            with self.assertRaises(UnsupportedAccess): ram.read(a,n)
    def test_thumb_literals(self):
        data=program()
        self.assertEqual(struct.unpack_from("<II",data),(0x2007fb00,FIXTURE+9))
        for i,target in enumerate(probe_targets()):
            pos=8+i*6
            op,mov,store=struct.unpack_from("<HHH",data,pos)
            self.assertEqual(op&0xff00,0x4900)
            self.assertEqual(struct.unpack_from("<I",data,((pos+4)&~3)+(op&255)*4)[0],target)
            self.assertEqual((mov,store),(0x202a+i,0x6008))
    def test_output_negative_controls(self):
        good="\n".join(hex(x) for x in [42,43,44,45,46,47,0,0])
        verify_output(good)
        for bad in [good.replace("0x2a","0x00"),good+"\n0x1",good.rsplit("\n",1)[0],good[:-1]+"1"]:
            with self.assertRaises(ValueError): verify_output(bad)
    def test_no_reserved_mapping(self):
        board=render_probe_board()
        self.assertNotIn("0x21000000",board)
        self.assertNotIn("activationWork",board)
        self.assertIn("size: 0x300000",board)
