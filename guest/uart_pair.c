#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define M(i) REG(0x20000000u+4u*(i))
#define DR REG(0x40039000u)
#define FR REG(0x40039018u)
#ifndef SIDE
#error SIDE required
#endif
void reset_handler(void);void fault(void);
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault};
void fault(void){M(6)=0x4641554c;for(;;)__asm volatile("nop");}
void reset_handler(void){
 for(unsigned i=1;i<7;i++)M(i)=0;
 for(unsigned i=0;i<32;i++)DR=(SIDE?0x80:0x40)+i;
 M(1)=FR;M(2)=0x1111;while(M(0)!=1)__asm volatile("nop");
 M(3)=FR;unsigned hash=0;
 for(unsigned i=0;i<32;i++)hash=hash*33u+DR;
 M(4)=hash;M(5)=FR;M(2)=0x2222;
 for(;;)__asm volatile("nop");
}
