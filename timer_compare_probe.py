"""Native delayed compare explicit-edge probe; not stock firmware or physical timing."""
import json
from pathlib import Path
import struct,subprocess,tempfile,uuid
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
EXPECTED=[259,0,0,0x1234,0,0,0,0,259,0,0,0x1234,3,0,257,6,259,0,0,0x1234,6,0,257,6,259,1,0,0x1234,7,0,257,6,0,0]
def run():
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-timer-") as folder:
        d=Path(folder);d.chmod(0o755)
        ld=(ROOT/"guest/probe.ld").read_text().replace("== 64","== 228")
        (d/"timer.ld").write_text(ld)
        subprocess.run(["clang","--target=arm-none-eabi","-mcpu=cortex-m55","-mthumb","-mfloat-abi=soft","-ffreestanding","-fno-builtin","-fno-stack-protector","-nostdlib","-fuse-ld=lld","-O2","-Wall","-Wextra","-Werror",f"-Wl,-T,{d/'timer.ld'}",str(ROOT/"guest/timer_compare.c"),"-o",str(d/"guest.elf")],check=True)
        subprocess.run(["llvm-objcopy","-O","binary",str(d/"guest.elf"),str(d/"program.bin")],check=True)
        raw=(d/"program.bin").read_bytes()
        if not 228<len(raw)<=65536:raise ValueError("fixture size")
        v=struct.unpack_from("<57I",raw)
        if v[0]!=0x2007fb00 or any(not v[i]&1 or not FIXTURE+228<=(v[i]&~1)<FIXTURE+len(raw) for i in (1,48,56)):raise ValueError("vectors")
        (d/"timer.cs").write_bytes((ROOT/"hardware/stimer_delayed.cs").read_bytes())
        (d/"board.repl").write_text(render_probe_board()+"\nstimer: Miscellaneous.G2DelayedCompare @ sysbus 0x40008800\n    IRQ32 -> nvic@32\n    IRQ40 -> nvic@40\n")
        lines=['include @/work/timer.cs','mach create "timer-probe"','machine LoadPlatformDescription @/work/board.repl','sysbus.stimer EstablishStableSource 3','sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000']
        for ops in ([],['sysbus.stimer Edges 1 99','sysbus.stimer Edges 3 3'],['sysbus.stimer Edges 3 3'],['sysbus.stimer Edges 3 1']):
            lines+=ops+['emulation RunFor "0.002"']+[f"sysbus ReadDoubleWord {0x20000000+4*i:#x}" for i in range(8)]
        lines+=['sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c','quit','']
        (d/"probe.resc").write_text("\n".join(lines))
        name="g2-timer-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"timer",d);print(out)
        if code or words(out)!=EXPECTED or "G2_TIMER_REJECT" in out or "There was an error executing" in out:raise ValueError("native timer probe failed")
    print(json.dumps({"status":"passed","probe":"delayed_compare_irq32_candidate","samples":EXPECTED,"physical_parity":False,"firmware_boot":False}))
if __name__=="__main__":run()
