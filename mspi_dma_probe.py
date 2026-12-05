"""Native MSPI DMA flash-to-SYSRAM candidate. Explicit service event, not physical timing."""
import json
import struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
from hardware.variant_reference import validate_mapping
EXPECTED=[1,0xdeadbeef,0,2,0x04030201,0x08070605,0,1,0x40,0x11223344,0x55667788,0x1234,0,0,0]
def run(negative=False):
    validate_mapping("MSPI1",0x40061000,0x400,21)
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-mspi-") as folder:
        d=Path(folder);d.chmod(0o755)
        subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror",*(["-DBAD_TARGET"] if negative else []),f"-Wl,-T,{ROOT/'guest/mspi_irq.ld'}",str(ROOT/"guest/mspi_dma.c"),"-o",str(d/"guest.elf")],check=True)
        subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
        raw=(d/"program.bin").read_bytes()
        if not 64<len(raw)<=65536:raise ValueError("fixture size")
        sp,pc=struct.unpack_from("<II",raw)
        if sp!=0x2007fb00 or not pc&1 or not FIXTURE+152<=(pc&~1)<FIXTURE+len(raw):raise ValueError("vectors")
        (d/"gpu.cs").write_bytes((ROOT/"hardware/mspi_nor_native.cs").read_bytes())
        (d/"board.repl").write_text(render_probe_board()+"\nmspiProbe: Miscellaneous.G2MspiNor @ sysbus 0x40061000\n    IRQ21 -> nvic@21\n")
        lines=['include @/work/gpu.cs','mach create "mspi-probe"','machine LoadPlatformDescription @/work/board.repl','sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','sysbus.mspiProbe EstablishFixtureReady','sysbus.mspiProbe EstablishDmaFixture','emulation RunFor "0.002"']
        for phase in range(1,5 if negative else 6):
            lines += ["sysbus ReadDoubleWord 0x20000004"]
            if phase==4:lines += ["sysbus.mspiProbe CommitFlash"]
            elif phase==5:lines += ["sysbus.mspiProbe ServiceDma"]
            else:lines += ["sysbus.mspiProbe ServiceTransfer"]
            lines += [f"sysbus WriteDoubleWord 0x20000000 {phase}",'emulation RunFor "0.002"']
        if not negative:lines += [f"sysbus ReadDoubleWord {0x20000000+4*i:#x}" for i in (*range(2,14),15)]+["sysbus ReadDoubleWord 0xe000ed28","sysbus ReadDoubleWord 0xe000ed2c"]
        (d/"probe.resc").write_text("\n".join(lines+['quit','']))
        name="g2-mspi-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"mspi-unknown" if negative else "mspi",d);print(out)
        if "Could not compile" in out or "There was an error executing" in out:raise ValueError("native setup")
        if negative:
            if "G2_MSPI_REJECT offset=100" not in out or "This machine has aborted." not in out:raise ValueError("DMA boundary negative control")
        elif code or words(out)!=list(range(1,6))+EXPECTED or "G2_MSPI_REJECT" in out:raise ValueError("DMA samples")
    print(json.dumps({"status":"passed","probe":"mspi_dma_bad_target" if negative else "mspi_dma_read","physical_parity":False,"firmware_boot":False}))
if __name__=="__main__":
    run(False)
    run(True)
