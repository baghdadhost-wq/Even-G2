#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define M(i) REG(0x20000000u+4u*(i))
#define S(o) REG(0x40061000u+(o))
#define DST 0x20080100u
void reset_handler(void);void fault(void);void irq(void);
__attribute__((section(".vectors"),used,aligned(256)))
const uintptr_t vectors[38]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault,[37]=(uintptr_t)irq};
static void phase(unsigned p){M(1)=p;while(M(0)!=p)__asm volatile("nop");}
void fault(void){M(15)=0x4641554c;for(;;)__asm volatile("nop");}
void irq(void){M(9)++;M(10)=S(0x204);S(0x208)=0x40;}
void reset_handler(void){
 for(unsigned i=1;i<16;i++)M(i)=0;
 REG(DST-4)=0x11223344;REG(DST)=0xdeadbeef;REG(DST+4)=0xdeadbeef;REG(DST+8)=0x55667788;
 S(0x84)=0x3010061;S(0xc)=0xb7;S(0)=0xc1;phase(1);
 S(0xc)=6;S(0)=0xc1;phase(2);
 S(8)=0x1000;S(0xc)=2;S(0)=0x800e1;S(0x10)=0x04030201;S(0x10)=0x08070605;phase(3);phase(4);
 S(0x208)=1;REG(0xe000e100)=1u<<21;S(0x200)=0x40;
#ifdef BAD_TARGET
 S(0x108)=0x2037fffc;
#else
 S(0x108)=DST;
#endif
 S(0x10c)=0x1000;S(0x110)=8;S(0x100)=3;
#ifndef BAD_TARGET
 M(2)=S(0x104);M(3)=REG(DST);M(4)=M(9);phase(5);
 M(5)=S(0x104);M(6)=REG(DST);M(7)=REG(DST+4);M(8)=S(0x204);
 M(11)=REG(DST-4);M(12)=REG(DST+8);M(13)=0x1234;
#endif
 for(;;)__asm volatile("nop");
}
