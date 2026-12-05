#include <stdint.h>
#define REG32(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define SYST_CSR REG32(0xe000e010u)
#define SYST_RVR REG32(0xe000e014u)
#define SYST_CVR REG32(0xe000e018u)
#define VTOR REG32(0xe000ed08u)
#define MAIL(i) REG32(0x20000000u + (i)*4u)
extern uint32_t __bss_start, __bss_end;
static volatile uint32_t ticks;
static uint32_t task_a, task_b;
void reset_handler(void);
void default_handler(void);
void systick_handler(void);
__attribute__((section(".vectors"),used,aligned(128)))
const uintptr_t vectors[16] = {
  0x2007fb00u,(uintptr_t)reset_handler,(uintptr_t)default_handler,
  (uintptr_t)default_handler,(uintptr_t)default_handler,(uintptr_t)default_handler,
  (uintptr_t)default_handler,(uintptr_t)default_handler,0,0,0,
  (uintptr_t)default_handler,(uintptr_t)default_handler,0,
  (uintptr_t)default_handler,(uintptr_t)systick_handler
};
void default_handler(void) { SYST_CSR=0; MAIL(0)=0x4641554cu; for (;;) __asm volatile("nop"); }
void systick_handler(void) { ++ticks; }
void reset_handler(void) {
  SYST_CSR=0;
  VTOR=0x438000u;
  __asm volatile("dsb\nisb" ::: "memory");
  for (volatile uint32_t *p=&__bss_start;p<&__bss_end;++p) *p=0;
  for (unsigned i=0;i<5;++i) MAIL(i)=0;
  MAIL(0)=0x47324f53u;
  // 1000 fixture clock cycles, NOT measured G2 timing.
  SYST_RVR=999; SYST_CVR=0; SYST_CSR=7;
  uint32_t seen=0;
  while (seen<4) {
    if (ticks>seen) {
      ++seen;
      if (seen&1) ++task_a; else ++task_b;
    }
  }
  SYST_CSR=0;
  MAIL(1)=seen; MAIL(2)=task_a; MAIL(3)=task_b;
  MAIL(4)=0x444f4e45u;
  for (;;) __asm volatile("nop");
}
