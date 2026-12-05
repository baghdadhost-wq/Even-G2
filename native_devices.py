"""Native architectural IRQ and GPIO diagnostics, not full G2 firmware."""
import json
import os
import time
import uuid
import re
import struct
import subprocess
import tempfile
from pathlib import Path
from emulator import ROOT, PINS, FIXTURE, render_probe_board

GPIO_VALUES=[0x91234567,0x91234567,0x08000001,0,0]
IRQ_VALUES=[42,85,0,0]
def gpio_guest():
    return struct.pack("<II10H3I",0x2007fb00,FIXTURE+9,
        0x4904,0x4a05,0x6808,0x6010,0x6808,0x6050,0x4903,0x6808,
        0x6090,0xe7fe,0x40010414,0x20000000,0x40010404)
def irq_guest():
    # Software-pended architectural IRQ0; handler writes 42 and returns.
    image=bytearray(0xd0)
    struct.pack_into("<II",image,0,0x2007fb00,FIXTURE+0x81)
    struct.pack_into("<I",image,64,FIXTURE+0xc1)
    struct.pack_into("<12H",image,0x80,0x4909,0x2001,0x6008,0x4909,0x6008,
                     0x4a09,0x6813,0x2b00,0xd0fc,0x2055,0x6050,0xe7fe)
    struct.pack_into("<III",image,0xa8,0xe000e100,0xe000e200,0x20000000)
    struct.pack_into("<4H",image,0xc0,0x4902,0x202a,0x6008,0x4770)
    struct.pack_into("<I",image,0xcc,0x20000000)
    return bytes(image)
def script(kind):
    gpio=kind.startswith("gpio")
    lines=['include @/work/gpio_inputs.cs'] if gpio else []
    lines+=['mach create "g2-native-device-probe"','machine LoadPlatformDescription @/work/board.repl']
    if kind=="gpio":
        lines+=['sysbus.gpioInputs Drive 4 0x91234567 0xffffffff','sysbus.gpioInputs Drive 0 0x08000001 0xffffffff']
    elif kind=="gpio-unknown":
        lines+=['sysbus.gpioInputs Drive 4 0x10000000 0x10000000']
    lines+=['sysbus LoadBinary @/work/program.bin 0x438000','cpu VectorTableOffset 0x438000','emulation RunFor "0.001"']
    lines += [f"sysbus ReadDoubleWord {0x20000000+4*i:#x}" for i in range(3 if gpio else 2)]
    return "\n".join(lines+['sysbus ReadDoubleWord 0xe000ed28','sysbus ReadDoubleWord 0xe000ed2c','quit',''])
def words(output):
    return [int(x,16) for x in re.findall(r"(?im)^\s*0x([0-9a-f]{1,8})\s*$",output)]
def check(kind,output,returncode):
    if "Could not compile" in output or "There was an error executing" in output:
        raise ValueError("native monitor setup failed")
    if kind=="gpio-unknown":
        # Diagnostic CpuAbortException, not physical bus-fault emulation.
        if ("G2_GPIO_REJECT: unknown or unsupported input read" not in output
                or "This machine has aborted." not in output or any(words(output)[:3])
                or "Out of memory" in output or "OutOfMemoryException" in output):
            raise ValueError("missing unknown-bank rejection evidence")
        return
    expected=GPIO_VALUES if kind=="gpio" else IRQ_VALUES
    if returncode or words(output)!=expected or "G2 GPIO unknown" in output:
        raise ValueError("native device probe failed")
def execute(cmd,name,kind,d):
    # Keep stdin open, matching the prior verified native startup harness.
    # An intentional CpuAbort stops virtual time; do not wait for RunFor to finish.
    abort_marker={"gpio-unknown":"G2_GPIO_REJECT:","timer-unknown":"G2_TIMER_REJECT offset=","uart-unknown":"G2_UART_REJECT offset=","gpu-unknown":"G2_GPU_REJECT offset=","mspi-unknown":"G2_MSPI_REJECT offset="}.get(kind)
    r,w=os.pipe()
    try:
        with (d/"console.log").open("wb") as sink:
            proc=subprocess.Popen(cmd,stdin=r,stdout=sink,stderr=subprocess.STDOUT)
            os.close(r);r=None
            try:
                deadline=time.monotonic()+60
                while proc.poll() is None:
                    if time.monotonic()>=deadline:
                        raise TimeoutError("native diagnostic timed out")
                    if abort_marker:
                        out=(d/"console.log").read_text(errors="replace")
                        if abort_marker in out and "This machine has aborted." in out:
                            break
                    time.sleep(0.1)
                if not abort_marker or proc.poll() is not None:
                    proc.wait(timeout=5)
            finally:
                if proc.poll() is None:
                    subprocess.run(["docker","rm","-f",name],capture_output=True,timeout=15)
                    try: proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill();proc.wait()
            return (d/"console.log").read_text(errors="replace"),proc.returncode
    finally:
        if r is not None: os.close(r)
        os.close(w)

def run(kind):
    p=PINS["renode"]
    identity=subprocess.check_output(["docker","image","inspect",p["image"],"--format","{{.Id}} {{.Os}}/{{.Architecture}}"],text=True).strip()
    if identity!=p["id"]+" "+p["platform"]: raise ValueError("native image mismatch")
    with tempfile.TemporaryDirectory(prefix="g2-devices-") as folder:
        d=Path(folder);d.chmod(0o755)
        gpio=kind.startswith("gpio")
        board=render_probe_board()
        if gpio:
            board+="\ngpioInputs: Miscellaneous.G2KnownGpioInputs @ sysbus 0x40010404\n"
            (d/"gpio_inputs.cs").write_bytes((ROOT/"hardware/gpio_inputs.cs").read_bytes())
        (d/"board.repl").write_text(board)
        (d/"program.bin").write_bytes(gpio_guest() if gpio else irq_guest())
        (d/"probe.resc").write_text(script(kind))
        name="g2-probe-"+uuid.uuid4().hex
        cmd=["docker","run","-i","--name",name,"--rm","--pull","never","--platform",p["platform"],"--network","none","--memory","1g","--cpus","1","--pids-limit","128","--cap-drop","ALL","--security-opt","no-new-privileges","--mount",f"type=bind,source={folder},target=/work,readonly",p["image"],"--disable-gui","--console","-p","-e","quit","/work/probe.resc"]
        out, code = execute(cmd,name,kind,d)
        print(out,flush=True)
        check(kind,out,code)
    print(json.dumps({"status":"passed","probe":kind,"firmware_boot":False,"physical_parity":False}))
if __name__=="__main__":
    for kind in ("gpio","irq","gpio-unknown"): run(kind)
