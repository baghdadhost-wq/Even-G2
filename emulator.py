"""Independent bounded memory model and native CPU diagnostic; not a full G2 board."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CONTRACT = json.loads((ROOT / "hardware/contract.json").read_text())
PINS = json.loads((ROOT / "hardware/reference.lock.json").read_text())
CANONICAL = (("itcm", 0, 0x40000), ("dtcm", 0x20000000, 0x80000),
             ("sysram", 0x20080000, 0x300000))
# Only a synthetic instruction image window. Not NVM controller emulation.
FIXTURE = 0x438000

class UnsupportedAccess(ValueError):
    pass

def validate_contract(c):
    regions = tuple((r["name"], r["start"], r["bytes"]) for r in c["memory"]["regions"])
    if regions != CANONICAL or c["memory"]["installed_bytes"] is not None:
        raise ValueError("unqualified change of reference memory")
    if c["soc"]["architecture"] != "Cortex-M55" or c["soc"]["clock_hz"] is not None:
        raise ValueError("unqualified CPU or clock")
    if c["qualification"] != "blocked" or not c["unknown"]:
        raise ValueError("hardware qualification requires independent evidence")
    return regions

class ReferenceRAM:
    """Host-side bounds diagnostic; real reset/retention/alias semantics unknown."""
    def __init__(self):
        self.regions = [(a, bytearray(n)) for _, a, n in validate_contract(CONTRACT)]
    def locate(self, address, size):
        if type(address) is not int or type(size) is not int or size <= 0:
            raise UnsupportedAccess("invalid access")
        for base, data in self.regions:
            if base <= address and address + size <= base + len(data):
                return data, address - base
        raise UnsupportedAccess("unmapped or cross-region access")
    def read(self, address, size):
        data, offset = self.locate(address, size)
        return bytes(data[offset:offset+size])
    def write(self, address, payload):
        data, offset = self.locate(address, len(payload))
        data[offset:offset+len(payload)] = payload

def render_probe_board():
    # Renode timing here is an execution fixture, never a claimed physical clock.
    lines = ['cpu: CPU.CortexM @ sysbus', '    cpuType: "cortex-m55"',
             '    nvic: nvic', '    PerformanceInMips: 10', '',
             'nvic: IRQControllers.NVIC @ sysbus 0xe000e000',
             '    systickFrequency: 1000000', '    -> cpu@0', '',
             'testcode: Memory.MappedMemory @ sysbus 0x438000', '    size: 0x10000', '']
    for name, address, size in validate_contract(CONTRACT):
        lines.extend([f"{name}: Memory.MappedMemory @ sysbus {address:#x}", f"    size: {size:#x}", ""])
    return "\n".join(lines)

def probe_targets():
    return [address + offset for _, address, size in CANONICAL for offset in (0,size-4)]

def program():
    # Thumb: ldr r1, literal; movs r0, value; str r0,[r1]; repeat; b .
    targets = probe_targets()
    code = []
    literal_start = (len(targets)*6+2+3)&~3
    for i,address in enumerate(targets):
        pc = i*6
        delta = literal_start + i*4 - ((pc+4)&~3)
        if not 0 <= delta <= 1020 or delta%4:
            raise ValueError("bad Thumb literal displacement")
        code.extend([0x4900 | (delta//4), 0x202a+i, 0x6008])
    code.append(0xe7fe)
    body = struct.pack("<"+"H"*len(code),*code)
    body += bytes(literal_start-len(body))
    return struct.pack("<II",0x2007fb00,FIXTURE+9)+body+struct.pack("<"+"I"*len(targets),*targets)

def probe_script():
    return "\n".join(['mach create "g2-reference-probe"',
        'machine LoadPlatformDescription @/work/probe.repl',
        'sysbus LoadBinary @/work/program.bin 0x438000',
        'cpu VectorTableOffset 0x438000','emulation RunFor "0.001"',
        *[f"sysbus ReadDoubleWord {a:#x}" for a in probe_targets()],
        'sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c','quit',''])

def verify_output(output):
    values = [int(x,16) for x in re.findall(r"(?im)^\s*0x([0-9a-f]{1,8})\s*$",output)]
    expected = list(range(42,48))+[0,0]
    if values != expected:
        raise ValueError("missing exact CPU boundary writes/fault evidence")

def native_probe():
    p=PINS["renode"]
    identity=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if identity != p["id"]+" "+p["platform"]:
        raise ValueError("unexpected native image identity")
    with tempfile.TemporaryDirectory(prefix="g2-probe-") as folder:
        d=Path(folder); d.chmod(0o755)
        (d/"probe.repl").write_text(render_probe_board())
        (d/"program.bin").write_bytes(program())
        (d/"probe.resc").write_text(probe_script())
        proc=subprocess.run(["docker","run","--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"],capture_output=True,text=True,timeout=120)
        output=proc.stdout+"\n"+proc.stderr
        print(output)
        if proc.returncode: raise ValueError("native CPU execution failed")
        verify_output(output)
    print(json.dumps({"status":"passed","scope":"synthetic CPU/reference RAM boundaries","firmware_boot":False,"physical_parity":False}))

def inventory():
    regions=validate_contract(CONTRACT)
    return {"reference_ram_bytes":sum(n for _,_,n in regions),"installed_ram_bytes":None,"unresolved":CONTRACT["unknown"],"qualification":"blocked"}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["inventory","native-probe","qualify"])
    args=parser.parse_args()
    if args.action=="native-probe": native_probe(); return 0
    print(json.dumps(inventory(),indent=2))
    return 2 if args.action=="qualify" else 0

if __name__=="__main__":
    raise SystemExit(main())
