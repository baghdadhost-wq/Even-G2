"""Native GPU surface register storage diagnostic, not rendering or DMA."""
import json
import struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
from hardware.variant_reference import validate_mapping
EXPECTED=[v for i in range(4) for v in (0x20000100+64*i,0x0401fff4 if i==2 else 0x0400000c,0x00030004)]+[0,0x1234,0,0]
def run(kind="positive"):
    negative=kind!="positive"
    macros={"status":"UNKNOWN_STATUS","unwritten":"UNWRITTEN","alignment":"BAD_BASE"}
    validate_mapping("GPU",0x40090000,0x10000,28)
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-gpu-") as folder:
        d=Path(folder);d.chmod(0o755)
        subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror",*(["-D"+macros[kind]] if negative else []),f"-Wl,-T,{ROOT/'guest/probe.ld'}",str(ROOT/"guest/gpu_surfaces.c"),"-o",str(d/"guest.elf")],check=True)
        subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
        raw=(d/"program.bin").read_bytes()
        if not 64<len(raw)<=65536:raise ValueError("fixture size")
        sp,pc=struct.unpack_from("<II",raw)
        if sp!=0x2007fb00 or not pc&1 or not FIXTURE+64<=(pc&~1)<FIXTURE+len(raw):raise ValueError("vectors")
        (d/"gpu.cs").write_bytes((ROOT/"hardware/gpu_surfaces_native.cs").read_bytes())
        (d/"board.repl").write_text(render_probe_board()+"\ngpuProbe: Miscellaneous.G2GpuSurfaces @ sysbus 0x40090000\n")
        lines=['include @/work/gpu.cs','mach create "gpu-probe"','machine LoadPlatformDescription @/work/board.repl','sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.002"']
        if not negative:
            lines += [f"sysbus ReadDoubleWord {0x20000000+4*i:#x}" for i in range(14)]+['sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c']
        (d/"probe.resc").write_text("\n".join(lines+['quit','']))
        name="g2-gpu-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"gpu-unknown" if negative else "gpu",d);print(out)
        if "Could not compile" in out or "There was an error executing" in out:raise ValueError("native setup")
        if negative:
            if ("G2_GPU_REJECT offset="+("B0" if kind=="status" else "0")) not in out or "This machine has aborted." not in out or "OutOfMemoryException" in out:raise ValueError("negative control")
        elif code or words(out)!=EXPECTED or "G2_GPU_REJECT" in out:raise ValueError("GPU samples")
    print(json.dumps({"status":"passed","probe":"gpu_surfaces_"+kind,"physical_parity":False,"firmware_boot":False}))
if __name__=="__main__":
    for kind in ("positive","status","unwritten","alignment"):run(kind)
