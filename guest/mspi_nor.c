#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define M(i) REG(0x20000000u+4u*(i))
#define S(o) REG(0x40061000u+(o))
void reset_handler(void);void fault(void);
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault};
static void phase(unsigned p){M(1)=p;while(M(0)!=p)__asm volatile("nop");}
void fault(void){M(15)=0x4641554c;for(;;)__asm volatile("nop");}
void reset_handler(void){
 for(unsigned i=1;i<16;i++)M(i)=0;
 S(0x84)=0x3010061;S(0xc)=0xb7;S(0)=0xc1;phase(1);
#ifdef NO_WREN
 S(8)=0x10ff;S(0xc)=2;S(0)=0x200e1;
#else
 M(2)=S(0);S(0xc)=6;S(0)=0xc1;phase(2);
 S(8)=0x10ff;S(0xc)=2;S(0)=0x200e1;S(0x10)=0x3412;phase(3);
 S(0xc)=5;S(0)=0x10441;phase(4);M(3)=S(0x14);phase(5);
 S(0xc)=5;S(0)=0x10441;phase(6);M(4)=S(0x14);
 S(0x84)=0x10861;S(4)=5;S(8)=0x1000;S(0xc)=0x6c;S(0)=0x10461;phase(7);M(5)=S(0x14);
 S(8)=0x10ff;S(0)=0x10461;phase(8);M(6)=S(0x14);
 S(0x84)=0x3010061;S(4)=0;S(0xc)=6;S(0)=0xc1;phase(9);
 S(8)=0x1000;S(0xc)=0x20;S(0)=0xe1;phase(10);phase(11);
 S(0x84)=0x10861;S(4)=5;S(8)=0x1000;S(0xc)=0x6c;S(0)=0x10461;phase(12);M(7)=S(0x14);M(8)=0x1234;
#endif
 for(;;)__asm volatile("nop");
}
