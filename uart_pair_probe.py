"""Two independent Cortex-M55 guests exchange actual FIFO bytes, host-stepped.
No physical FPC pin, UART rate, IRQ or electrical behavior claim."""
import json,struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
def digest(start):
    h=0
    for i in range(32):h=(h*33+start+i)&0xffffffff
    return h
def run():
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-pair-") as folder:
        d=Path(folder);d.chmod(0o755)
        (d/"uart.cs").write_bytes((ROOT/"hardware/uart_pair_native.cs").read_bytes())
        (d/"board.repl").write_text(render_probe_board()+"\nuartProbe: Miscellaneous.G2UartPair @ sysbus 0x40039000\n")
        lines=['include @/work/uart.cs']
        for i in range(2):
            subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror","-DSIDE="+str(i),f"-Wl,-T,{ROOT/'guest/probe.ld'}",str(ROOT/"guest/uart_pair.c"),"-o",str(d/"guest.elf")],check=True)
            subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/f"guest{i}.bin")],check=True)
            raw=(d/f"guest{i}.bin").read_bytes();sp,pc=struct.unpack_from("<II",raw)
            if not 64<len(raw)<=65536 or sp!=0x2007fb00 or not pc&1 or not FIXTURE+64<=(pc&~1)<FIXTURE+len(raw):raise ValueError("guest vector")
            lines += [f'mach create "side{i}"',f'mach set "side{i}"',"machine LoadPlatformDescription @/work/board.repl",f'sysbus.uartProbe JoinFixture "testpair" {i}',"sysbus.uartProbe EstablishStableFifo 0 0",f"sysbus LoadBinary @/work/guest{i}.bin 0x438000","cpu VectorTableOffset 0x438000"]
        lines += ['emulation RunFor "0.002"']
        for i in range(2):lines += [f'mach set "side{i}"',"sysbus ReadDoubleWord 0x20000008","sysbus.uartProbe DeliverToPeer"]
        for i in range(2):lines += [f'mach set "side{i}"',"sysbus WriteDoubleWord 0x20000000 1"]
        lines += ['emulation RunFor "0.002"']
        for i in range(2):lines += [f'mach set "side{i}"',*[f"sysbus ReadDoubleWord {0x20000000+4*j:#x}" for j in range(1,7)],"sysbus ReadDoubleWord 0xe000ed28","sysbus ReadDoubleWord 0xe000ed2c"]
        (d/"probe.resc").write_text("\n".join(lines+["quit",""]))
        name="g2-pair-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","2g","--cpus","2","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"uart-pair",d);print(out)
        expected=[0x1111,0x1111]+[v for start in (0x80,0x40) for v in (0x38,0x2222,0xc0,digest(start),0x90,0,0,0)]
        if code or words(out)!=expected or any(x in out for x in ("There was an error executing","Could not compile","This machine has aborted")):raise ValueError("paired guest transfer")
    print(json.dumps({"status":"passed","guest_bytes_each_direction":32,"physical_fpc":False,"firmware_boot":False}))
if __name__=="__main__":run()
