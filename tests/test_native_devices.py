import struct
import unittest
from emulator import FIXTURE
from native_devices import gpio_guest,irq_guest,script,check,GPIO_VALUES,IRQ_VALUES
class NativeDeviceTests(unittest.TestCase):
    def test_gpio_vectors_and_literals(self):
        data=gpio_guest()
        self.assertEqual(struct.unpack_from("<II",data),(0x2007fb00,FIXTURE+9))
        self.assertEqual(struct.unpack_from("<III",data,28),(0x40010414,0x20000000,0x40010404))
    def test_irq_vector_and_literals(self):
        data=irq_guest()
        self.assertEqual(struct.unpack_from("<I",data,64)[0],FIXTURE+0xc1)
        for offset,target in [(0x80,0xa8),(0x86,0xac),(0x8a,0xb0),(0xc0,0xcc)]:
            ins=struct.unpack_from("<H",data,offset)[0]
            self.assertEqual(((offset+4)&~3)+(ins&255)*4,target)
    def test_script_negative_is_partial(self):
        self.assertIn("Drive 4 0x10000000 0x10000000",script("gpio-unknown"))
        self.assertNotIn("Drive",script("irq"))
    def test_checks(self):
        f=lambda v:"\n".join(map(hex,v))
        for kind,expected in [("gpio",GPIO_VALUES),("irq",IRQ_VALUES)]:
            check(kind,f(expected),0)
            for bad in [expected[:-1],expected[:-1]+[1],[0]*len(expected)]:
                with self.assertRaises(ValueError):check(kind,f(bad),0)
        check("gpio-unknown","G2_GPIO_REJECT: unknown or unsupported input read\nThis machine has aborted.\n"+f([0]*5),0)
        with self.assertRaises(ValueError):check("gpio-unknown",f([0]*5),0)
        with self.assertRaises(ValueError):check("gpio-unknown","G2_GPIO_REJECT: unknown or unsupported input read",0)
        with self.assertRaises(ValueError):check("gpio-unknown","G2_GPIO_REJECT: unknown or unsupported input read\nThis machine has aborted.\nOut of memory.",0)
        with self.assertRaises(ValueError):check("gpio-unknown","G2_GPIO_REJECT: unknown or unsupported input read\nThis machine has aborted.\n"+f(GPIO_VALUES),0)
