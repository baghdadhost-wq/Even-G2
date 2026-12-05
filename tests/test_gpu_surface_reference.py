import unittest
from hardware.gpu_surface_reference import SurfaceRegisters,UnqualifiedGPU
class GPUReferenceTests(unittest.TestCase):
    def configure(self,q,i,base,stride,fmt=4,mode=0,w=4,h=3):
        q.write(i*16,base);q.write(i*16+4,fmt<<24|mode<<16|(stride&65535));q.write(i*16+8,h<<16|w)
    def test_four_surfaces(self):
        q=SurfaceRegisters()
        for i in range(4):
            base=0x20000000+64*i
            self.configure(q,i,base,12)
            self.assertEqual(q.read(16*i+4),0x0400000c)
            self.assertEqual(q.bounds(i,(base,base+32)),(base,base+32))
    def test_negative_stride(self):
        q=SurfaceRegisters();self.configure(q,2,0x20000018,-12)
        self.assertEqual(q.bounds(2,(0x20000000,0x20000020)),(0x20000000,0x20000020))
        with self.assertRaises(UnqualifiedGPU):q.bounds(2,(0x20000001,0x20000020))
    def test_layout_guards(self):
        q=SurfaceRegisters()
        for stride,fmt,mode,w in ((7,4,0,4),(12,0x12,0,4),(12,4,2,4),(12,4,0,0)):
            self.configure(q,0,0x20000000,stride,fmt,mode,w)
            with self.assertRaises(UnqualifiedGPU):q.bounds(0,(0x20000000,0x20000100))
        self.configure(q,0,0xfffffffc,12)
        with self.assertRaises(UnqualifiedGPU):q.bounds(0,(0xffff0000,1<<32))
    def test_unknown_and_alignment(self):
        q=SurfaceRegisters()
        for offset in (0,0xb0,0xc0,0x1c,True):
            with self.assertRaises(UnqualifiedGPU):q.read(offset)
        for offset in (0xb0,0xc0,0x1c,True):
            with self.assertRaises(UnqualifiedGPU):q.write(offset,0)
        with self.assertRaises(UnqualifiedGPU):q.write(0,3)
        with self.assertRaises(UnqualifiedGPU):q.write(4,1<<32)
