"""Conservative MRAM HAL request descriptor; no ROM calls, programming or keys."""
import hashlib
from pathlib import Path
BLOB="a54bcf3e75d3ce6449759a1266a0fe9fb13549a7"
def request(destination,words,*,wide=False):
    if type(destination) is not int or type(words) is not int or type(wide) is not bool or words<=0:raise ValueError("invalid request")
    if destination%4 or (wide and (destination%16 or words%4)):raise ValueError("alignment")
    # Restrict this diagnostic to existing application MRAM, never secure reservation.
    if not 0x410000<=destination<destination+4*words<=0x800000:raise ValueError("application bounds")
    return (destination-0x400000)//4,words
def verify_sdk(path):
    raw=Path(path).read_bytes()
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=BLOB:raise ValueError("SDK identity")
    s=raw.decode()
    for token in ("(uint32_t)pui32Dst & 0x3","(uint32_t)pui32Dst & 0xf","ui32NumWords & 0x3","- AM_HAL_MRAM_ADDR) >> 2","am_hal_pwrctrl_rom_enable();","nv_program_main2(","am_hal_pwrctrl_rom_disable();"):
        if token not in s:raise ValueError("source mismatch")
if __name__=="__main__":
    import sys
    verify_sdk(sys.argv[1])
