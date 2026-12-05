"""Two native CPU instances with independent reference RAM, not a physical link model."""
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
from emulator import PINS, program, probe_targets, render_probe_board

def payload(start):
    if type(start) is not int or not 1<=start<=250: raise ValueError("invalid fixture value")
    data=bytearray(program())
    for i in range(6): struct.pack_into("<H",data,10+6*i,0x2000|start+i)
    return bytes(data)

def script():
    lines=[]
    for side in ("left","right"):
        lines.extend([f'mach create "g2-{side}"',
            f'mach set "g2-{side}"',
            "machine LoadPlatformDescription @/work/probe.repl",
            f"sysbus LoadBinary @/work/{side}.bin 0x438000",
            "cpu VectorTableOffset 0x438000"])
    lines.append('emulation RunFor "0.001"')
    for side in ("left","right"):
        lines.extend([f'mach set "g2-{side}"',*[f"sysbus ReadDoubleWord {a:#x}" for a in probe_targets()],
          "sysbus ReadDoubleWord 0xe000ed28","sysbus ReadDoubleWord 0xe000ed2c"])
    return "\n".join(lines+["quit",""])

def check(output):
    words=[int(x,16) for x in re.findall(r"(?im)^\s*0x([0-9a-f]{1,8})\s*$",output)]
    if words!=list(range(42,48))+[0,0]+list(range(84,90))+[0,0]:
        raise ValueError("dual CPU independence evidence missing")

def run():
    p=PINS["renode"]
    actual=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if actual!=p["id"]+" "+p["platform"]: raise ValueError("native image identity mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-dual-") as folder:
        d=Path(folder);d.chmod(0o755)
        (d/"probe.repl").write_text(render_probe_board())
        (d/"left.bin").write_bytes(payload(42));(d/"right.bin").write_bytes(payload(84))
        (d/"dual.resc").write_text(script())
        cmd=["docker","run","--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","2g","--cpus","2","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/dual.resc"]
        proc=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
        output=proc.stdout+"\n"+proc.stderr
        print(output)
        if proc.returncode: raise ValueError("dual native CPU probe failed")
        check(output)
    print(json.dumps({"status":"passed","scope":"two synthetic Cortex-M55 instances with isolated reference address spaces","fpc_emulated":False,"firmware_boot":False,"physical_parity":False}))
if __name__=="__main__": run()
