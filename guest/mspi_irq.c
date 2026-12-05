#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define M(i) REG(0x20000000u+4u*(i))
#define S(o) REG(0x40061000u+(o))
void reset_handler(void);void fault(void);void irq(void);
__attribute__((section(".vectors"),used,aligned(256)))
const uintptr_t vectors[38]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault,[37]=(uintptr_t)irq};
static void phase(unsigned p){M(1)=p;while(M(0)!=p)__asm volatile("nop");}
void fault(void){M(15)=0x4641554c;for(;;)__asm volatile("nop");}
void irq(void){M(9)++;M(10)=S(0x204);S(0x208)=1;}
void reset_handler(void){
 for(unsigned i=1;i<16;i++)M(i)=0;
 REG(0xe000e100)=1u<<21;S(0x200)=1;
 S(0x84)=0x3010061;S(0xc)=0xb7;S(0)=0xc1;phase(1);
 M(2)=M(9);M(3)=S(0x204);
 S(0x200)=0;S(0xc)=6;S(0)=0xc1;phase(2);
 M(4)=M(9);M(5)=S(0x204);S(0x208)=1;S(0x200)=1;
 S(8)=0x1000;S(0xc)=2;S(0)=0x100e1;S(0x10)=0x12;phase(3);
 M(6)=M(9);phase(4); /* explicit flash commit; no additional transfer IRQ */
 M(7)=M(9);S(0xc)=6;S(0)=0xc1;phase(5);
 S(8)=0x1000;S(0xc)=0x20;S(0)=0xe1;phase(6);phase(7); /* reset fixture before erase commits */
 M(8)=S(0x204);S(0x84)=0x10861;S(4)=5;S(8)=0x1000;S(0xc)=0x6c;S(0)=0x10461;phase(8);
 M(11)=S(0x14);M(12)=M(9);M(13)=0x1234;
 for(;;)__asm volatile("nop");
}
