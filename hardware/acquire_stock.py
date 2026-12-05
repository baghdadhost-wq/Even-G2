"""Acquire exact official reference only; no install, flashing, or firmware boot."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.request
from . import audit,nvm
from .components import inventory as component_inventory

URL="https://cdn.evenreal.co/firmware/a0d486afe862a9121657477b98667c95.bin"
SHA="363198f8d543a5c1181d8a213e9077285cb865700a1885c8dc7c1b9324fd0e05"
PARSER_BLOB="8258b1414661c98675a39ff23fc6a41ad8a36f19"
SIZE=4482361
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): raise ValueError("unexpected vendor redirect")
def download():
    opener=urllib.request.build_opener(NoRedirect())
    with opener.open(urllib.request.Request(URL,headers={"User-Agent":"Even-G2-reference/1"}),timeout=45) as response:
        if response.geturl()!=URL: raise ValueError("unexpected vendor URL")
        data=response.read(SIZE+1)
    if len(data)!=SIZE or hashlib.sha256(data).hexdigest()!=SHA:
        raise ValueError("bundle identity mismatch")
    return data
def parser(repo):
    repo=Path(repo).resolve()
    audit.audit(repo)
    p=repo/"tools/blackwall_package.py"
    if p.is_symlink() or audit.blob(p.read_bytes())!=PARSER_BLOB:
        raise ValueError("parser identity mismatch")
    spec=importlib.util.spec_from_file_location("pinned_blackwall_package",p)
    m=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=m
    spec.loader.exec_module(m)
    return m
def run(repo):
    m=parser(repo)
    data=download()
    parsed=m.parse_bundle(data)
    verified=component_inventory(parsed)
    components={c.name:c.payload for c in parsed}
    pins=nvm.REFERENCE["stock_reference"]
    with tempfile.TemporaryDirectory(prefix="even-g2-private-") as temp:
        p=Path(temp)
        (p/"boot.bin").write_bytes(components["ota/s200_bootloader.bin"])
        (p/"main.bin").write_bytes(components["ota/s200_firmware_ota.bin"][32:])
        nvm.preflight(p/"boot.bin",p/"main.bin")
    return {"status":"verified_stock_input_identity","version":pins["version"],
            "component_names":verified,"component_count":len(verified),
            "bundle_bytes":len(data),"bundle_sha256":SHA,
            "boot_bytes":pins["boot"]["bytes"],"main_bytes":pins["main"]["bytes"],
            "firmware_boot":False,"physical_parity":False}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("blackwall")
    args=p.parse_args()
    try: print(json.dumps(run(args.blackwall)))
    except Exception as exc:
        print(json.dumps({"status":"failed","error_type":type(exc).__name__,"firmware_boot":False}))
        raise SystemExit(1)
