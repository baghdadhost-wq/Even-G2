"""Compile and execute an original freestanding guest on the unchanged probe board.
Not an installable OS, stock reset-path or physical qualification.
"""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import uuid
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
EXPECTED=[0x47324f53,4,2,2,0x444f4e45,0,0]

def validate(raw):
    if not 64<len(raw)<=65536: raise ValueError("fixture image size")
    v=struct.unpack_from("<16I",raw)
    if v[0]!=0x2007fb00: raise ValueError("fixture stack")
    for i in [1,2,3,4,5,6,7,11,12,14,15]:
        if not v[i]&1 or not FIXTURE+64<=(v[i]&~1)<FIXTURE+len(raw):
            raise ValueError("invalid handler vector")

def build(d):
    src=ROOT/"guest"
    cmd=["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft",
         "-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld",
         "-O2","-Wall","-Wextra","-Werror",f"-Wl,-T,{src/'probe.ld'}",
         str(src/"kernel.c"),"-o",str(d/"guest.elf")]
    subprocess.run(cmd,check=True)
    subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
    raw=(d/"program.bin").read_bytes();validate(raw)
    return raw

def run():
    p=PINS["renode"]
    identity=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if identity!=p["id"]+" "+p["platform"]: raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-guest-") as folder:
        d=Path(folder);d.chmod(0o755);raw=build(d)
        board=render_probe_board()
        (d/"board.repl").write_text(board)
        lines=['mach create "original-g2-guest"','machine LoadPlatformDescription @/work/board.repl',
               'sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000',
               'sysbus WriteDoubleWord 0x20000100 0xffffffff',
               'sysbus WriteDoubleWord 0x20000104 0xffffffff',
               'sysbus WriteDoubleWord 0x20000108 0xffffffff',
               'emulation RunFor "0.020"']
        lines += [f"sysbus ReadDoubleWord {0x20000000+4*i:#x}" for i in range(5)]
        lines += ['sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c','quit','']
        (d/"probe.resc").write_text("\n".join(lines))
        name="g2-guest-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],
             "--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL",
             "--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",
             p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        output,code=execute(cmd,name,"guest",d)
        print(output)
        if code or words(output)!=EXPECTED or "This machine has aborted" in output:
            raise ValueError("original guest execution failed")
        print(json.dumps({"status":"passed","scope":"original freestanding guest on unchanged synthetic board",
                          "bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
                          "board_sha256":hashlib.sha256(board.encode()).hexdigest(),
                          "stock_firmware_boot":False,"physical_parity":False,"installable":False}))
if __name__=="__main__": run()
