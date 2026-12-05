"""Fail-closed milestone dependency check; does not certify physical evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from emulator import render_probe_board,inventory

ROOT=Path(__file__).resolve().parent
def validate(plan,board):
    if plan["schema"]!=1 or plan["release_qualified"] is not False:
        raise ValueError("release qualification is not available")
    if hashlib.sha256(board.encode()).hexdigest()!=plan["board_fixture_sha256"]:
        raise ValueError("reference probe board changed; independent review required")
    seen={}
    for s in plan["stages"]:
        ident=s["id"]
        if not re.fullmatch(r"[HO]\d{2}",ident) or ident in seen:
            raise ValueError("invalid or duplicate stage")
        deps=s["deps"]
        if len(set(deps))!=len(deps) or any(d not in seen for d in deps):
            raise ValueError("dependency missing or out of order")
        if s["status"] not in ("verified","in_progress","blocked") or not s["acceptance"]:
            raise ValueError("invalid stage")
        if s["status"]!="blocked" and any(seen[d]["status"]!="verified" for d in deps):
            raise ValueError("stage advanced before prerequisite")
        if s["status"]=="verified":
            ev=s.get("evidence",{})
            if not re.fullmatch(r"[a-f0-9]{40}",ev.get("commit","")) or type(ev.get("run")) is not int or ev["run"]<=0:
                raise ValueError("verified stage lacks recorded evidence")
        if ident.startswith("O") and s["status"]!="blocked":
            raise ValueError("physical hardware phase not qualified")
        seen[ident]=s
    required={f"H{i:02}" for i in range(1,14)}|{f"O{i:02}" for i in range(1,7)}
    if set(seen)!=required:
        raise ValueError("required stage missing")
    if seen["O01"]["deps"]!=["H13"] or seen["H13"]["deps"]!=["H12"]:
        raise ValueError("physical acceptance gate removed")
    return [s["id"] for s in seen.values() if s["status"]!="verified" and all(seen[d]["status"]=="verified" for d in s["deps"])]
def main():
    plan=json.loads((ROOT/"milestones.json").read_text())
    eligible=validate(plan,render_probe_board())
    print(json.dumps({"eligible_for_work":eligible,"verified_scoped":[s["id"] for s in plan["stages"] if s["status"]=="verified"],"physical_qualification":inventory()["qualification"],"installable":False},indent=2))
if __name__=="__main__":main()
