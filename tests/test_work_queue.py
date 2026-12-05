import copy,json,unittest
from work_queue import ROOT,validate,REQUIRED
class WorkQueueTests(unittest.TestCase):
    def setUp(self):
        self.q=json.loads((ROOT/"work-queue.json").read_text())
        self.m=json.loads((ROOT/"milestones.json").read_text())
    def test_coverage(self):
        self.assertTrue(REQUIRED<=set(validate(self.q,self.m)))
    def test_repository_scope(self):
        self.q["write_repository"]="baghdadhost-wq/G2-Virtual-Lab"
        with self.assertRaises(ValueError):validate(self.q,self.m)
    def test_no_unqualified_promotion(self):
        self.q["checkpoint"]["os_unlocked"]=True
        with self.assertRaises(ValueError):validate(self.q,self.m)
    def test_missing_evidence(self):
        self.q["tracks"][0]["status"]="verified_scoped"
        with self.assertRaises(ValueError):validate(self.q,self.m)
    def test_missing_lane(self):
        self.q["tracks"].pop()
        with self.assertRaises(ValueError):validate(self.q,self.m)
