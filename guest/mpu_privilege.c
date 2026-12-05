/* Synthetic Cortex-M55 privilege test. Adapted from G2-Virtual-Lab
 * emulation/mpu_privilege_fixture.c blob 743a0182a079413facb20bef94f5fdfa90b9aa90.
 * Same isolated fixture; no actual G2 or TrustZone permission claim. */
#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
#define TARGET 0x20001000u
#define OLD 0x12345678u
#define NEW 0x87654321u
#ifndef PRIVILEGED_ONLY
#error PRIVILEGED_ONLY required
#endif
static void sync(void){__asm volatile("dsb\nisb" ::: "memory");}
static void idle(void){for(;;)__asm volatile("nop");}
static void region(unsigned index,uint32_t base,uint32_t last,unsigned flags){
 REG(0xe000ed98)=index;REG(0xe000ed9c)=base|flags;REG(0xe000eda0)=(last&~31u)|1u;
}
void fault(void){
 uint32_t ipsr;__asm volatile("mrs %0, ipsr":"=r"(ipsr));
 MAIL(4)=ipsr;MAIL(5)=REG(0xe000ed28);MAIL(6)=REG(0xe000ed2c);MAIL(7)=REG(0xe000ed34);MAIL(8)=REG(TARGET);MAIL(0)=0xfa17;idle();
}
void reset_handler(void){
 for(unsigned i=0;i<10;i++)MAIL(i)=0;
 REG(TARGET)=OLD;MAIL(9)=(REG(0xe000ed90)>>8)&255u;
 REG(0xe000ed94)=0;sync();REG(0xe000edc0)=0x44;
 region(0,0x438000,0x447fff,6);region(1,0x20000000,0x20000fff,3);
 region(2,TARGET,TARGET+31,PRIVILEGED_ONLY?1u:3u);
 region(3,0x20001020,0x2007ffff,3);
 REG(0xe000ed24)|=1u<<16;REG(0xe000ed94)=5;sync();
 MAIL(1)=REG(0xe000ed94)&7;MAIL(2)=REG(TARGET);
 uint32_t control=1;
 __asm volatile("msr control, %0\nisb"::"r"(control):"memory");
 __asm volatile("mrs %0, control":"=r"(control));
 MAIL(3)=0x50|(control&3u);REG(TARGET)=NEW;sync();MAIL(8)=REG(TARGET);MAIL(0)=0x600d;idle();
}
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault};
