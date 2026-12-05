ENTRY(reset_handler)
MEMORY {
  CODE (rx) : ORIGIN = 0x438000, LENGTH = 64K
  RAM (rw) : ORIGIN = 0x20000100, LENGTH = 0x7fa00
}
SECTIONS {
  .vectors : { KEEP(*(.vectors)) } > CODE
  .text : { *(.text*) *(.rodata*) } > CODE
  .ARM.exidx : { *(.ARM.exidx*) } > CODE
  .data : { *(.data*) } > RAM
  .bss (NOLOAD) : { . = ALIGN(4); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; } > RAM
  /DISCARD/ : { *(.comment*) *(.note*) }
  ASSERT(SIZEOF(.vectors) == 152, "vector size")
  ASSERT(__bss_end <= 0x2007fb00, "BSS overlaps stack")
  ASSERT(SIZEOF(.data) == 0, "initialized data unsupported in diagnostic")
}
