"""Validate durable parallel work queue; never grant hardware qualification."""
import argparse,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO="baghdadhost-wq/Even-G2"
READ_ONLY={"baghdadhost-wq/"+x for x in ("Faceclaw-Extended","G2-Virtual-Lab","G2-Development-Hub")}
REQUIRED={"cpu-memory","silicon-wiring","storage","boot-reset","timers-irq","dma-buses","fpc-uart","gpu","display","ble","sensors-touch-audio","power-battery","stock-boot","physical-recovery"}
def validate(q,stages,root=ROOT):
    if q["schema"]!=1 or q["write_repository"]!=REPO or set(q["read_only_repositories"])!=READ_ONLY:
        raise ValueError("repository policy")
    cp=q["checkpoint"]
    if not re.fullmatch(r"[0-9a-f]{40}",cp["reviewed_commit"]) or any(cp[k] is not False for k in ("physical_parity","stock_full_boot","os_unlocked")):
        raise ValueError("unqualified checkpoint")
    if any(type(cp[k]) is not int or cp[k]<=0 for k in ("host_tests","host_run","native_gpu_run","native_uart_run","foundation_run")):
        raise ValueError("missing checkpoint evidence")
    known={s["id"] for s in stages["stages"] if s["id"].startswith("H")}
    seen={}
    for t in q["tracks"]:
        ident=t["id"]
        if ident in seen or not t["stages"] or not set(t["stages"])<=known or t["kind"]!="isolated_research":
            raise ValueError("invalid hardware track")
        if t["status"] not in ("ready","in_progress","pending_ci","blocked","verified_scoped") or not all(t[k] for k in ("next","acceptance","integration_blocked_by","regression")):
            raise ValueError("missing work scope")
        if t["status"]=="verified_scoped":
            ev=t.get("evidence",{})
            if not re.fullmatch(r"[a-f0-9]{40}",ev.get("commit","")) or type(ev.get("run")) is not int or ev["run"]<=0 or not ev.get("scope"):
                raise ValueError("missing verification evidence")
        if t["status"]=="pending_ci" and not t.get("pending"):
            raise ValueError("missing pending run")
        for name in t["regression"]:
            if not re.fullmatch(r"test_[a-z0-9_]+\.py",name) or not (root/"tests"/name).is_file():
                raise ValueError("unknown regression file")
        seen[ident]=t
    if not REQUIRED<=set(seen) or q["locked"]!=[{"id":"replacement-os","status":"blocked","requires":"H13 verified and explicit independent physical acceptance"}]:
        raise ValueError("coverage or OS gate")
    return seen
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--matrix",action="store_true")
    args=ap.parse_args()
    q=json.loads((ROOT/"work-queue.json").read_text())
    m=json.loads((ROOT/"milestones.json").read_text())
    tracks=validate(q,m)
    if args.matrix:
        print(json.dumps({"include":[{"track":i,"tests":" ".join(t["regression"])} for i,t in tracks.items()]}))
    else:
        print(json.dumps({"checkpoint":q["checkpoint"],"ready":[{"id":i,"next":t["next"]} for i,t in tracks.items() if t["status"]=="ready"],"unresolved":[{"id":i,"status":t["status"],"blockers":t["integration_blocked_by"]} for i,t in tracks.items()],"os_locked":True},indent=2))
if __name__=="__main__":main()
