#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
#define GPU 0x40090000u
void reset_handler(void);void fault(void);
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault};
void fault(void){MAIL(2)=0x4641554c;for(;;)__asm volatile("nop");}
void reset_handler(void){
 for(unsigned i=0;i<4;i++)MAIL(i)=0;
#ifdef UNKNOWN_STATUS
 MAIL(0)=REG(GPU+0xe8);
#elif defined(UNWRITTEN)
 MAIL(0)=REG(GPU+0xf0);
#elif defined(BAD_BASE)
 REG(GPU+0xf0)=0x20000101;
#elif defined(DRAW)
 REG(GPU+0x100)=2;
#else
 REG(GPU+0xf0)=0x20000100;REG(GPU+0xf4)=4;
 MAIL(0)=REG(GPU+0xf0);MAIL(1)=REG(GPU+0xf4);MAIL(3)=0x1234;
#endif
 for(;;)__asm volatile("nop");
}
