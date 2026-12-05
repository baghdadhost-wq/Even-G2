"""Native synthetic MPU permission diagnostic; not physical G2 or TrustZone."""
import json,struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
def run(privileged_only):
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-mpu-priv-") as folder:
        d=Path(folder);d.chmod(0o755)
        subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror","-DPRIVILEGED_ONLY="+str(int(privileged_only)),f"-Wl,-T,{ROOT/'guest/probe.ld'}",str(ROOT/"guest/mpu_privilege.c"),"-o",str(d/"guest.elf")],check=True)
        subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
        raw=(d/"program.bin").read_bytes()
        sp,pc=struct.unpack_from("<II",raw)
        if not 64<len(raw)<=65536 or sp!=0x2007fb00 or not pc&1 or not FIXTURE+64<=(pc&~1)<FIXTURE+len(raw):raise ValueError("fixture")
        (d/"board.repl").write_text(render_probe_board())
        lines=['mach create "mpu-priv-probe"','machine LoadPlatformDescription @/work/board.repl','sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.002"']
        addresses=[0x20000000+4*i for i in range(10)]+[0x20001000]+[0xe000ed28,0xe000ed2c]
        lines += [f"sysbus ReadDoubleWord {a:#x}" for a in addresses]+['quit','']
        (d/"probe.resc").write_text("\n".join(lines))
        name="g2-mpu-priv-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"mpu",d);print(out)
        v=words(out)
        expected=[0xfa17,5,0x12345678,0x51,4,0x82,0,0x20001000,0x12345678] if privileged_only else [0x600d,5,0x12345678,0x51,0,0,0,0,0x87654321]
        tail=[0x12345678,0x82,0] if privileged_only else [0x87654321,0,0]
        if code or len(v)!=13 or v[:9]!=expected or v[9]<4 or v[10:]!=tail or any(x in out for x in ("There was an error executing","This machine has aborted","Could not compile")):raise ValueError("MPU samples")
    print(json.dumps({"status":"passed","privileged_only":privileged_only,"physical_parity":False,"trustzone_verified":False,"firmware_boot":False}))
if __name__=="__main__":
    run(False)
    run(True)
