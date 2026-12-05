"""Original synthetic Thumb guest exercising native GPIO output storage; no firmware bytes."""
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import uuid
from emulator import ROOT,PINS,FIXTURE,render_probe_board
from native_devices import execute,words
from hardware.output_reference import REGS
from hardware.pincfg_reference import BASE

RAM=0x20000000
KEY=0x40010400
# Independently selected expected values (not computed from the implementation).
OPS=[
    ("w",KEY,0x73),("w",BASE+4,0x103),("w",BASE+8,0x303),("w",KEY,0),
    ("w",REGS["WTS"],7),("r",REGS["WT"],2),
    ("w",REGS["ENS"],4),("w",REGS["WTS"],4),("r",REGS["WT"],6),
    ("w",REGS["WTC"],0),("r",REGS["WT"],6),
    ("w",REGS["WTC"],2),("r",REGS["WT"],4),
    ("w",REGS["ENC"],4),("w",REGS["WTC"],4),("r",REGS["WT"],4),
    ("r",REGS["EN"],0),("r",REGS["WT"]+4,0),
]
EXPECTED=[v for op,a,v in OPS if op=="r"]+[0,0]
def program():
    code=[];fixups=[];literals=[];sample=0
    def ldr(reg,value):
        fixups.append((len(code),reg,len(literals)))
        literals.append(value);code.append(0)
    for op,a,v in OPS:
        ldr(1,a)
        if op=="w":ldr(0,v);code.append(0x6008)
        else:
            code.append(0x6808);ldr(1,RAM+4*sample);code.append(0x6008);sample+=1
    code.append(0xe7fe)
    pool=(len(code)*2+3)&~3
    for i,reg,j in fixups:
        delta=pool+j*4-((i*2+4)&~3)
        if not 0<=delta<=1020 or delta%4:raise ValueError("literal bounds")
        code[i]=0x4800|(reg<<8)|(delta//4)
    raw=struct.pack("<"+"H"*len(code),*code)
    return struct.pack("<II",0x2007fb00,FIXTURE+9)+raw+bytes(pool-len(raw))+struct.pack("<"+"I"*len(literals),*literals)
def main():
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]:raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-output-") as folder:
        d=Path(folder);d.chmod(0o755)
        (d/"board.repl").write_text(render_probe_board()+"\nunsupported: Miscellaneous.G2FirstUnsupported @ sysbus 0x40000000\n")
        (d/"stop.cs").write_bytes((ROOT/"hardware/first_unsupported.cs").read_bytes())
        (d/"program.bin").write_bytes(program())
        lines=['include @/work/stop.cs','mach create "g2-output-probe"','machine LoadPlatformDescription @/work/board.repl',
               'sysbus.unsupported EnablePadKeyReference','sysbus.unsupported EnablePinConfigReference','sysbus.unsupported EnableOutputReference',
               'sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.001"']
        lines += [f"sysbus ReadDoubleWord {RAM+4*i:#x}" for i in range(len(EXPECTED)-2)]
        lines += ['sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c','quit','']
        (d/"probe.resc").write_text("\n".join(lines))
        name="g2-output-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out,code=execute(cmd,name,"output",d)
        print(out)
        if code or words(out)!=EXPECTED or "G2_FIRST_UNSUPPORTED" in out or "There was an error executing" in out:raise ValueError("native output probe failed")
    print(json.dumps({"status":"passed","probe":"native_gpio_output_reference","samples":EXPECTED[:-2],"firmware_boot":False,"physical_parity":False}))
if __name__=="__main__":main()
