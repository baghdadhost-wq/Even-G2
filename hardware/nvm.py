"""Reference image validation only: no MRAM controller, ROM bypass or boot claim."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from types import MappingProxyType

ROOT=Path(__file__).resolve().parents[1]
REFERENCE=json.loads(Path(__file__).with_name("nvm_reference.json").read_text())
APP_START=0x410000
APP_END=0x800000
BOOT_BOUNDARY=0x438000
class UnavailableBytes(ValueError): pass

class ImageView:
    """Sparse exact bytes. Unprovided areas are unknown, not invented erased bytes."""
    def __init__(self,segments):
        data=[]
        for address,payload in segments:
            if type(address) is not int or not isinstance(payload,bytes) or not payload:
                raise ValueError("invalid segment")
            if address<APP_START or address+len(payload)>APP_END:
                raise ValueError("segment outside application NVM")
            data.append((address,payload))
        data.sort()
        if any(a+len(p)>b for (a,p),(b,q) in zip(data,data[1:])):
            raise ValueError("overlapping images")
        self._segments=tuple(data)
    def read(self,address,size):
        if type(address) is not int or type(size) is not int or size<=0:
            raise ValueError("invalid read")
        for a,p in self._segments:
            if a<=address and address+size<=a+len(p):
                return p[address-a:address-a+size]
        raise UnavailableBytes("unprovided or cross-segment bytes")
    def write(self,*args):
        raise UnavailableBytes("read-only image view; no NVM write model")

def external(path):
    p=Path(path).resolve()
    if p.is_relative_to(ROOT): raise ValueError("vendor input must be outside repository")
    return p
def validate_bytes(data,spec,limit):
    start=spec["address"]
    if not APP_START<=start<limit<=APP_END or not 8<=spec["bytes"]<=limit-start:
        raise ValueError("image manifest exceeds partition")
    if len(data)!=spec["bytes"] or hashlib.sha256(data).hexdigest()!=spec["sha256"]:
        raise ValueError("image identity mismatch")
    sp,reset=struct.unpack_from("<II",data)
    if (sp,reset)!=(spec["sp"],spec["reset"]) or sp%8 or not 0x20000000<=sp<=0x20380000:
        raise ValueError("invalid vector identity")
    if not reset&1 or not start<=(reset&~1)<start+len(data):
        raise ValueError("reset entry outside exact image")
    return data
def load(path,spec,limit):
    p=external(path)
    if not p.is_file() or p.stat().st_size!=spec["bytes"]:
        raise ValueError("missing or incorrect image size")
    with p.open("rb") as f:
        data=f.read(spec["bytes"]+1)
    return validate_bytes(data,spec,limit)
def preflight(boot,main):
    pins=REFERENCE["stock_reference"]
    images=[]
    for path,role,limit in [(boot,"boot",BOOT_BOUNDARY),(main,"main",APP_END)]:
        spec=pins[role];images.append((spec["address"],load(path,spec,limit)))
    return ImageView(images)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--boot");parser.add_argument("--main")
    args=parser.parse_args()
    if not args.boot or not args.main:
        print(json.dumps({"status":"blocked","reason":"exact authorized private input files not supplied","firmware_boot":False}))
        return 2
    preflight(args.boot,args.main)
    print(json.dumps({"status":"verified_input_identity","firmware_boot":False,"physical_parity":False}))
    return 0
if __name__=="__main__": raise SystemExit(main())
