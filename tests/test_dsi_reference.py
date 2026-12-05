import unittest
from hardware.dsi_reference import *
class DSITests(unittest.TestCase):
    def test_video(self):
        for m in (1,2):self.assertTrue(video_counts(m,12,12))
        self.assertTrue(video_counts(3,13,12))
        for args in ((0,12,12),(1,13,12),(3,12,12),(True,12,12)):
            with self.assertRaises(ValueError):video_counts(*args)
    def test_count(self):
        self.assertEqual(switch_count(40,4,8,12),40)
        for args in ((39,4,8,12),(65536,4,8,12),(40,4,256,0)):
            with self.assertRaises(ValueError):switch_count(*args)
    def test_polarity(self):
        self.assertEqual(polarity_mask(5),(0,2))
        self.assertEqual(polarity_mask(0),())
        with self.assertRaises(ValueError):polarity_mask(16)
