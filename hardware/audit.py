"""Read-only evidence audit; no reference model is used to execute firmware."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

PINS=json.loads(Path(__file__).with_name("reference.lock.json").read_text())["blackwall"]
def blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def parse(data):
    result={}; name=None
    for line in data.decode().splitlines():
        if not line.strip() or line.lstrip().startswith(("//","#")): continue
        if not line[0].isspace():
            match=re.fullmatch(r"(\w+):\s*(.+)",line)
            if not match or match[1] in result: raise ValueError("ambiguous declaration")
            name=match[1]; result[name]=[match[2]]
        else:
            if name is None: raise ValueError("orphan property")
            result[name].append(line.strip())
    if not result: raise ValueError("empty model")
    return result
def compare(a,b):
    a,b=parse(a),parse(b)
    return {"counts":[len(a),len(b)],"stock_only":sorted(a.keys()-b.keys()),
        "faceclaw_only":sorted(b.keys()-a.keys()),
        "changed":sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]),
        "pc_dependent_stock":sorted(k for k,v in a.items() if any(re.search(r"pc:",x,re.I) for x in v)),
        "reserved_window":{k: v.get("activationWork") for k,v in [("stock",a),("faceclaw",b)]},
        "shared_hardware_qualified":False}
def audit(folder):
    folder=Path(folder)
    head=subprocess.check_output(["git","-C",str(folder),"rev-parse","HEAD"],text=True).strip()
    if head!=PINS["revision"]: raise ValueError("wrong upstream revision")
    sources=[]
    for name in ("stock24","faceclaw38"):
        path=folder/"models"/name/"board.repl"
        if path.is_symlink(): raise ValueError("symlinked source")
        data=path.read_bytes()
        if blob(data)!=PINS["boards"][name]: raise ValueError("wrong upstream blob")
        sources.append(data)
    return compare(*sources)
if __name__=="__main__":
    print(json.dumps(audit(sys.argv[1]),indent=2))
