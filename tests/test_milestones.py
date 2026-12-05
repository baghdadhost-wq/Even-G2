import copy
import json
import unittest
from milestones import ROOT,validate
from emulator import render_probe_board
class MilestoneTests(unittest.TestCase):
    def setUp(self):
        self.p=json.loads((ROOT/"milestones.json").read_text())
        self.board=render_probe_board()
    def stage(self,i):return next(s for s in self.p["stages"] if s["id"]==i)
    def test_plan(self):
        self.assertIn("H05",validate(self.p,self.board))
    def test_modified_board(self):
        with self.assertRaises(ValueError):validate(self.p,self.board+"\n")
    def test_missing_evidence(self):
        self.stage("H01").pop("evidence")
        with self.assertRaises(ValueError):validate(self.p,self.board)
    def test_skipped_dependency(self):
        self.stage("H06")["status"]="in_progress"
        with self.assertRaises(ValueError):validate(self.p,self.board)
    def test_os_gate(self):
        self.stage("O01")["deps"]=[]
        self.stage("O01")["status"]="in_progress"
        with self.assertRaises(ValueError):validate(self.p,self.board)
    def test_missing_stage(self):
        self.p["stages"].pop()
        with self.assertRaises(ValueError):validate(self.p,self.board)
    def test_release_blocked(self):
        self.p["release_qualified"]=True
        with self.assertRaises(ValueError):validate(self.p,self.board)
