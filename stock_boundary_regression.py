"""Reproduce exact stock diagnostic boundaries, not boot qualification."""
import json,subprocess,sys
from pathlib import Path
def assess(rows,role):
    expected={"boot":("0x0042174e","0x400201bc"),"main":("0x005055fe","0x4000885c")}[role]
    if len(rows)!=1:raise ValueError("missing or duplicate stop")
    r=rows[0]
    if (r.get("role"),r.get("pc"),r.get("address"),r.get("operation"),r.get("width_bytes"),r.get("status"),r.get("firmware_boot"),r.get("physical_parity"))!=(role,*expected,"read",4,"stopped_at_unsupported_mmio",False,False):raise ValueError("changed diagnostic boundary")
    if role=="boot" and (r.get("pincfg_writes"),r.get("output_writes"))!=(59,12):raise ValueError("GPIO sequence differs")
    return {"role":role,"pc":expected[0],"address":expected[1],"scope":"exact stock entry diagnostic; no reset/ROM qualification"}
def run(repo):
    for role in ("boot","main"):
        args=[sys.executable,str(Path(__file__).with_name("stock_stop.py")),repo,"--reference-reset-read","--role",role]
        if role=="boot":args+=["--padkey-reference","--pincfg-reference","--output-reference"]
        p=subprocess.run(args,capture_output=True,text=True,timeout=180)
        if p.returncode:raise ValueError("stock diagnostic failed: "+role)
        rows=[json.loads(l) for l in p.stdout.splitlines() if l.startswith("{")]
        print(json.dumps(assess(rows,role)),flush=True)
if __name__=="__main__":run(sys.argv[1])
