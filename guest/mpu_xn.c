/* Synthetic Cortex-M55 XN test, adapted from G2-Virtual-Lab
 * emulation/mpu_execute_fixture.c blob 100b298f4abe35571fc10ce8550ee2fbeef6cc1e.
 * No physical G2 permission claim. */
#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
#define TARGET 0x20001000u
#define CODE 0x4770202au
#ifndef EXECUTE_NEVER
#error EXECUTE_NEVER required
#endif
static void sync(void){__asm volatile("dsb\nisb" ::: "memory");}
static void idle(void){for(;;)__asm volatile("nop");}
void fault(void){
 uint32_t ipsr;__asm volatile("mrs %0, ipsr":"=r"(ipsr));
 MAIL(4)=ipsr;MAIL(5)=REG(0xe000ed28);MAIL(6)=REG(0xe000ed2c);MAIL(7)=REG(0xe000ed34);MAIL(0)=0xfa17;idle();
}
void reset_handler(void){
 for(unsigned i=0;i<10;i++)MAIL(i)=0;
 REG(TARGET)=CODE;MAIL(9)=(REG(0xe000ed90)>>8)&255u;
 REG(0xe000ed94)=0;sync();REG(0xe000edc0)=0x44;REG(0xe000ed98)=0;
 REG(0xe000ed9c)=TARGET|6u|(EXECUTE_NEVER?1u:0u);
 REG(0xe000eda0)=TARGET|1u;REG(0xe000ed24)|=1u<<16;REG(0xe000ed94)=5;sync();
 MAIL(1)=REG(0xe000ed94)&7;MAIL(2)=REG(TARGET);MAIL(3)=0x51;
 MAIL(8)=((uint32_t(*)(void))(TARGET|1u))();MAIL(0)=0x600d;idle();
}
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault};
