"""Native synthetic MPU permission diagnostic; not physical G2 or TrustZone."""
import json,struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
def run(execute_never):
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-mpu-xn-") as folder:
        d=Path(folder);d.chmod(0o755)
        subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror","-DEXECUTE_NEVER="+str(int(execute_never)),f"-Wl,-T,{ROOT/'guest/probe.ld'}",str(ROOT/"guest/mpu_xn.c"),"-o",str(d/"guest.elf")],check=True)
        subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
        raw=(d/"program.bin").read_bytes()
        sp,pc=struct.unpack_from("<II",raw)
        if not 64<len(raw)<=65536 or sp!=0x2007fb00 or not pc&1 or not FIXTURE+64<=(pc&~1)<FIXTURE+len(raw):raise ValueError("fixture")
        (d/"board.repl").write_text(render_probe_board())
        lines=['mach create "mpu-xn-probe"','machine LoadPlatformDescription @/work/board.repl','sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.002"']
        addresses=[0x20000000+4*i for i in range(10)]+[0x20001000]+[0xe000ed28,0xe000ed2c]
        lines += [f"sysbus ReadDoubleWord {a:#x}" for a in addresses]+['quit','']
        (d/"probe.resc").write_text("\n".join(lines))
        name="g2-mpu-xn-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"mpu",d);print(out)
        v=words(out)
        expected=[0xfa17,5,0x4770202a,0x51,4,1,0] if execute_never else [0x600d,5,0x4770202a,0x51,0,0,0]
        tail=[0x4770202a,1,0] if execute_never else [0x4770202a,0,0]
        if code or len(v)!=13 or v[:7]!=expected or v[8]!=(0 if execute_never else 42) or v[9]<=0 or v[10:]!=tail or any(x in out for x in ("There was an error executing","This machine has aborted","Could not compile")):raise ValueError("MPU XN samples")
    print(json.dumps({"status":"passed","execute_never":execute_never,"physical_parity":False,"trustzone_verified":False,"firmware_boot":False}))
if __name__=="__main__":
    run(False)
    run(True)
