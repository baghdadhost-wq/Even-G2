import unittest
from hardware.uart_fifo_reference import UARTQueues,FIFOUnavailable
class UARTQueueTests(unittest.TestCase):
    def test_order_and_capacity(self):
        q=UARTQueues(0)
        for i in range(32):q.guest_tx(i);q.supply_rx(0x800+i)
        with self.assertRaises(FIFOUnavailable):q.guest_tx(32)
        with self.assertRaises(FIFOUnavailable):q.supply_rx(32)
        self.assertEqual([q.take_tx() for _ in range(32)],list(range(32)))
        self.assertEqual([q.guest_rx() for _ in range(32)],list(range(0x800,0x820)))
        with self.assertRaises(FIFOUnavailable):q.guest_rx()
    def test_width(self):
        q=UARTQueues(1)
        for v in (-1,256,True):
            with self.assertRaises(FIFOUnavailable):q.guest_tx(v)
        for v in (-1,4096,True):
            with self.assertRaises(FIFOUnavailable):q.supply_rx(v)
    def test_isolation(self):
        q=[UARTQueues(i) for i in range(4)]
        self.assertEqual([v.irq for v in q],[15,16,17,18])
        q[2].guest_tx(1)
        with self.assertRaises(FIFOUnavailable):q[3].take_tx()
        self.assertEqual(q[2].take_tx(),1)
        with self.assertRaises(ValueError):UARTQueues(4)
