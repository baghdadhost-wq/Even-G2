"""Independent actual Thumb reads that must stop, not return fabricated values."""
import json,struct,subprocess,tempfile,uuid
from pathlib import Path
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute

def guest(address):
    # Reset entry: LDR r1, literal; LDR r0,[r1]; B .; NOP; literal.
    return struct.pack("<II4HI",0x2007fb00,FIXTURE+9,0x4901,0x6808,0xe7fe,0xbf00,address)

def run(offset):
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-timer-negative-") as folder:
        d=Path(folder);d.chmod(0o755)
        (d/"timer.cs").write_bytes((ROOT/"hardware/stimer_delayed.cs").read_bytes())
        (d/"board.repl").write_text(render_probe_board()+"\nstimer: Miscellaneous.G2DelayedCompare @ sysbus 0x40008800\n    IRQ32 -> nvic@32\n    IRQ40 -> nvic@40\n")
        (d/"program.bin").write_bytes(guest(0x40008800+offset))
        lines=['include @/work/timer.cs','mach create "timer-negative"','machine LoadPlatformDescription @/work/board.repl','sysbus.stimer EstablishStableSource 3']
        if offset==0x20:lines+=['sysbus WriteDoubleWord 0x40008820 4','sysbus.stimer Edges 3 2']
        lines+=['sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.001"','quit','']
        (d/"probe.resc").write_text("\n".join(lines))
        name="g2-timer-negative-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"timer-unknown",d)
        print(out,flush=True)
        if f"G2_TIMER_REJECT offset={offset:X}" not in out or "This machine has aborted." not in out or any(s in out for s in ("OutOfMemoryException","Out of memory","There was an error executing","Could not compile")):
            raise ValueError("no verified diagnostic rejection")
    print(json.dumps({"probe":"timer_negative","status":"passed","offset":hex(offset),"scope":"diagnostic rejection only, not physical fault"}))
if __name__=="__main__":
    for offset in (0x5c,0x20):run(offset)
