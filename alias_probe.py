"""Synthetic native alias shared backing; no TrustZone or installed capacity claim."""
import json,struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
PAIRS=((0x100,0x10000100),(0x3fffc,0x1003fffc),(0x20000200,0x30000200),(0x2007fffc,0x3007fffc))
EXPECTED=list(range(0x41,0x49))+[0,0x1234]+[v for i in range(4) for v in [0x42+2*i]*2]+[0,0]
def board():
    s=render_probe_board()
    for name,base,alias in (("itcm",0,0x10000000),("dtcm",0x20000000,0x30000000)):
        old=f"{name}: Memory.MappedMemory @ sysbus {base:#x}"
        if s.count(old)!=1:raise ValueError("fixture mismatch")
        s=s.replace(old,f"{name}: Memory.MappedMemory @ {{ sysbus {base:#x}; sysbus {alias:#x} }}")
    return s
def run():
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-alias-") as folder:
        d=Path(folder);d.chmod(0o755)
        subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror",f"-Wl,-T,{ROOT/'guest/probe.ld'}",str(ROOT/"guest/alias.c"),"-o",str(d/"guest.elf")],check=True)
        subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
        raw=(d/"program.bin").read_bytes()
        sp,pc=struct.unpack_from("<II",raw)
        if not 64<len(raw)<=65536 or sp!=0x2007fb00 or not pc&1 or not FIXTURE+64<=(pc&~1)<FIXTURE+len(raw):raise ValueError("fixture")
        (d/"board.repl").write_text(board())
        lines=['mach create "alias-probe"','machine LoadPlatformDescription @/work/board.repl','sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.002"']
        addresses=[0x20000000+4*i for i in range(10)]+[a for pair in PAIRS for a in pair]+[0xe000ed28,0xe000ed2c]
        lines += [f"sysbus ReadDoubleWord {a:#x}" for a in addresses]+['quit','']
        (d/"probe.resc").write_text("\n".join(lines))
        name="g2-alias-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"alias",d);print(out)
        if code or words(out)!=EXPECTED or any(x in out for x in ("There was an error executing","This machine has aborted","Could not compile")):raise ValueError("alias samples")
    print(json.dumps({"status":"passed","extra_backing_bytes":0,"physical_parity":False,"trustzone_verified":False,"firmware_boot":False}))
if __name__=="__main__":run()
