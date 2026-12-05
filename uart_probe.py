"""Native UART0 DR/FR fixture; no baud, IRQ, FPC or physical timing proof."""
import json
import struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
from hardware.variant_reference import validate_mapping
EXPECTED=[0xc1,0x69,0x39,0,0x1234,0,0,0xc1,0x69,0x39,0,0x1234,1,0x199,0,0]
def run(negative=False):
    validate_mapping("UART0",0x40039000,0x400,15)
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-uart-") as folder:
        d=Path(folder);d.chmod(0o755)
        subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror",*(["-DNEGATIVE"] if negative else []),f"-Wl,-T,{ROOT/'guest/probe.ld'}",str(ROOT/"guest/uart.c"),"-o",str(d/"guest.elf")],check=True)
        subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
        raw=(d/"program.bin").read_bytes()
        if not 64<len(raw)<=65536:raise ValueError("fixture size")
        sp,pc=struct.unpack_from("<II",raw)
        if sp!=0x2007fb00 or not pc&1 or not FIXTURE+64<=(pc&~1)<FIXTURE+len(raw):raise ValueError("vectors")
        (d/"uart.cs").write_bytes((ROOT/"hardware/uart_native.cs").read_bytes())
        (d/"board.repl").write_text(render_probe_board()+"\nuartProbe: Miscellaneous.G2UartFifo @ sysbus 0x40039000\n")
        lines=['include @/work/uart.cs','mach create "uart-probe"','machine LoadPlatformDescription @/work/board.repl','sysbus.uartProbe EstablishStableFifo 1 0','sysbus.uartProbe SupplySequence 0x900 32','sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.002"']
        if not negative:
            reads=[f"sysbus ReadDoubleWord {0x20000000+4*i:#x}" for i in range(7)]
            lines+=reads+['sysbus.uartProbe ExpectTxSequence 0x40 32','sysbus.uartProbe ObserveLines 1 1','sysbus WriteDoubleWord 0x20000014 1','emulation RunFor "0.002"']+reads+['sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c']
        (d/"probe.resc").write_text("\n".join(lines+['quit','']))
        name="g2-uart-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"uart-unknown" if negative else "uart",d);print(out)
        if "Could not compile" in out or "There was an error executing" in out:raise ValueError("native setup")
        if negative:
            if "G2_UART_REJECT offset=2C" not in out or "This machine has aborted." not in out or "OutOfMemoryException" in out:raise ValueError("negative control")
        elif code or words(out)!=EXPECTED or "G2_UART_REJECT" in out:raise ValueError("UART samples")
    print(json.dumps({"status":"passed","probe":"uart_unknown_config" if negative else "uart_stable_fifo","physical_parity":False,"firmware_boot":False}))
if __name__=="__main__":
    run()
    run(True)
