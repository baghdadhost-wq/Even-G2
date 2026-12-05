"""Exact stock entry-point diagnostics; NOT power-on, NVM or full hardware emulation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
import uuid
from emulator import ROOT,PINS,render_probe_board
from hardware import acquire_stock,nvm
from hardware.components import inventory
from native_devices import words
from hardware.pwrctrl_reference import reset_word

PATTERN=re.compile(r"G2_FIRST_UNSUPPORTED pc=([0-9a-fA-F]+) address=([0-9a-fA-F]+) operation=(read|write) width=([124])")
UNMAPPED=re.compile(r"non existing peripheral|unmapped|unhandled (?:read|write)",re.I)

def board():
    # Same CPU/RAM/fixture clock; replace only synthetic code window with exact
    # file-backed ranges INSIDE the already documented application NVM.
    s=render_probe_board()
    marker="testcode: Memory.MappedMemory @ sysbus 0x438000\n    size: 0x10000\n"
    if s.count(marker)!=1: raise ValueError("unexpected reference board")
    pins=nvm.REFERENCE["stock_reference"]
    # Native host page alignment only, entirely inside existing reference NVM.
    # Padding is not verified physical content. It is excluded from any boot claim.
    images=""
    for role,limit in (("boot",nvm.BOOT_BOUNDARY),("main",nvm.APP_END)):
        spec=pins[role]
        aligned=(spec["bytes"]+0xfff)&~0xfff
        if spec["address"]+aligned>limit: raise ValueError("alignment exceeds partition")
        images+=f"{role}image: Memory.MappedMemory @ sysbus {spec['address']:#x}\n    size: {aligned:#x}\n"
    return s.replace(marker,images)+"\nunsupported: Miscellaneous.G2FirstUnsupported @ sysbus 0x40000000\n"

def classify(log,role,reference_reset=False):
    match=PATTERN.search(log)
    if not match:
        # Allowlisted diagnostic categories, never publish the raw firmware trace.
        reasons=[]
        for key,pattern in {
            "compile":r"Could not compile|error CS[0-9]+",
            "platform":r"Error E[0-9]+|There was an error executing|Could not find|Could not create",
            "alignment":r"align|page size|multiple of",
            "loaded":r"Loading block",
            "cpu_start":r"Setting initial values:",
            "aborted":r"This machine has aborted",
            "unmapped":UNMAPPED.pattern,
            "fault":r"HardFault|UsageFault|BusFault|SecureFault",
        }.items():
            if re.search(pattern,log,re.I):reasons.append(key)
        # Compiler errors are public diagnostic-source failures, not guest data.
        cs_errors=sorted(set(re.findall(r"error (CS\d+)",log)))
        # Setup error before a firmware load may contain only our own board/source.
        if "loaded" not in reasons:
            for line in log.splitlines():
                if re.search(r"error CS\d+|Error E\d+|There was an error executing|Could not compile|must be.*align|multiple of",line,re.I):
                    print(json.dumps({"setup_diagnostic":line[:350]}),flush=True)
        final_words=words(log)
        report={"role":role,"diagnostic_categories":reasons,"compiler_codes":cs_errors}
        if len(final_words)==5 and "cpu_start" in reasons:
            report["last_pc"]=f"0x{final_words[0]:08x}"
            report["cfsr"]=f"0x{final_words[1]:08x}"
            report["hfsr"]=f"0x{final_words[2]:08x}"
            report["itcm_40_zero"]=final_words[3]==0
            report["itcm_44_zero"]=final_words[4]==0
        # Explicit hypothesis only. A completed bounded window in zero ITCM is
        # evidence of missing initialization in this diagnostic, not hardware failure.
        snapshots=re.findall(r"G2_REFERENCE_RESET_READ address=40021000 value=([0-9A-Fa-f]{8})",log)
        if (reference_reset and snapshots==[f"{reset_word():08X}"]
                and reasons==["loaded","cpu_start"]
                and len(final_words)==5 and final_words[0] in (0x40,0x42,0x44,0x46)
                and final_words[1:]==[0,0,0,0]
                and "OutOfMemoryException" not in log and "Out of memory" not in log):
            return {"role":role,"reference_reset_snapshot":True,
                    "status":"bounded_window_ended_in_zero_itcm","last_pc":report["last_pc"],
                    "itcm_range":"0x00000040-0x00000047","itcm_zero_bytes":8,
                    "cfsr":report["cfsr"],"hfsr":report["hfsr"],
                    "firmware_boot":False,"physical_parity":False}
        # Expose only first unmapped address/PC, never guest data.
        m=re.search(r"\[cpu:\s*(0x[0-9a-f]+)\].*?(?:from|to) non existing peripheral at (0x[0-9a-f]+)",log,re.I)
        if m: report["first_unmapped"]={"pc":m.group(1),"address":m.group(2)}
        print(json.dumps(report),flush=True)
        raise ValueError("no verified first unsupported MMIO")
    if UNMAPPED.search(log[:match.start()]) or "There was an error executing" in log or "Could not compile" in log:
        raise ValueError("earlier unmodeled access or setup error")
    if "This machine has aborted." not in log[match.end():] or "OutOfMemoryException" in log:
        raise ValueError("missing clean diagnostic abort")
    pc,address,op,width=match.groups()
    pc,address,width=int(pc,16),int(address,16),int(width)
    if not 0x410000<=pc<0x800000 or not 0x40000000<=address<0x50000000:
        raise ValueError("unexpected boundary")
    snapshots=re.findall(r"G2_REFERENCE_RESET_READ address=40021000 value=([0-9A-Fa-f]{8})",log[:match.start()])
    if reference_reset and snapshots!=[f"{reset_word():08X}"]:
        raise ValueError("missing exact one-read reset snapshot")
    if not reference_reset and snapshots:
        raise ValueError("baseline unexpectedly enabled reset snapshot")
    return {"role":role,"reference_reset_snapshot":reference_reset,"status":"stopped_at_unsupported_mmio","pc":f"0x{pc:08x}","address":f"0x{address:08x}","operation":op,"width_bytes":width,"firmware_boot":False,"physical_parity":False}

def execute(d,role,reference_reset=False):
    p=PINS["renode"]
    name="g2-stock-stop-"+uuid.uuid4().hex
    cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],
         "--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges",
         "--mount",f"type=bind,source={d},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
    r,w=os.pipe()
    try:
        with (d/"private.log").open("wb") as sink:
            proc=subprocess.Popen(cmd,stdin=r,stdout=sink,stderr=subprocess.STDOUT)
            os.close(r);r=None
            try:
                deadline=time.monotonic()+60
                while proc.poll() is None:
                    log=(d/"private.log").read_text(errors="replace")
                    if PATTERN.search(log) and "This machine has aborted." in log: break
                    if time.monotonic()>deadline: raise TimeoutError("diagnostic time limit")
                    time.sleep(.1)
            finally:
                if proc.poll() is None:
                    subprocess.run(["docker","rm","-f",name],capture_output=True,timeout=15)
                    try:proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
        log=(d/"private.log").read_text(errors="replace")
        return classify(log,role,reference_reset)
    finally:
        if r is not None:os.close(r)
        os.close(w)

def run(upstream,bundle=None,reference_reset=False):
    data=Path(bundle).read_bytes() if bundle else acquire_stock.download()
    if len(data)!=acquire_stock.SIZE or hashlib.sha256(data).hexdigest()!=acquire_stock.SHA:
        raise ValueError("wrong stock bundle")
    m=acquire_stock.parser(upstream)
    parsed=m.parse_bundle(data);inventory(parsed)
    files={c.name:c.payload for c in parsed}
    boot=files["ota/s200_bootloader.bin"];main=files["ota/s200_firmware_ota.bin"][32:]
    pins=nvm.REFERENCE["stock_reference"]
    nvm.validate_bytes(boot,pins["boot"],nvm.BOOT_BOUNDARY)
    nvm.validate_bytes(main,pins["main"],nvm.APP_END)
    p=PINS["renode"]
    ident=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if ident!=p["id"]+" "+p["platform"]: raise ValueError("wrong native image")
    failed=False
    for role in ("boot","main"):
        with tempfile.TemporaryDirectory(prefix="g2-stock-stop-") as folder:
            d=Path(folder);d.chmod(0o755)
            (d/"boot.bin").write_bytes(boot);(d/"main.bin").write_bytes(main)
            (d/"stop.cs").write_bytes((ROOT/"hardware/first_unsupported.cs").read_bytes())
            (d/"board.repl").write_text(board())
            lines=['include @/work/stop.cs','mach create "g2-stock-entry-diagnostic"','machine LoadPlatformDescription @/work/board.repl',
                   *(['sysbus.unsupported EnableReferenceResetSnapshot'] if reference_reset else []),
                   'sysbus LoadBinary @/work/boot.bin 0x410000','sysbus LoadBinary @/work/main.bin 0x438000',
                   f"cpu VectorTableOffset {pins[role]['address']:#x}",'emulation RunFor "1"','cpu PC','sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c','sysbus ReadDoubleWord 0x40','sysbus ReadDoubleWord 0x44','quit','']
            (d/"probe.resc").write_text("\n".join(lines))
            try: print(json.dumps(execute(d,role,reference_reset)),flush=True)
            except Exception as exc:
                # No raw private trace or vendor bytes in Actions.
                print(json.dumps({"role":role,"status":"inconclusive","error_type":type(exc).__name__,"reason":str(exc) if isinstance(exc,ValueError) else "execution or setup failure","firmware_boot":False}),flush=True)
                failed=True
    return 1 if failed else 0

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("blackwall");ap.add_argument("--bundle");ap.add_argument("--reference-reset-read",action="store_true")
    args=ap.parse_args()
    try: raise SystemExit(run(args.blackwall,args.bundle,args.reference_reset_read))
    except Exception as e:
        print(json.dumps({"status":"setup_failed","error_type":type(e).__name__,"firmware_boot":False}))
        raise SystemExit(1)
