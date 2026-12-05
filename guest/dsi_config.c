#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
#define DSI 0x400a8000u
void reset_handler(void);void fault(void);
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault};
void fault(void){MAIL(3)=0x4641554c;for(;;)__asm volatile("nop");}
void reset_handler(void){
 for(unsigned i=0;i<5;i++)MAIL(i)=0;
#ifdef UNKNOWN_STATUS
 MAIL(0)=REG(DSI+0x0);
#elif defined(UNWRITTEN)
 MAIL(0)=REG(DSI+0x44);
#elif defined(BAD_BASE)
 REG(DSI+0x58)=0;
#elif defined(DRAW)
 REG(DSI+0xa0)=16;
#else
 REG(DSI+0x44)=40;REG(DSI+0x58)=2;REG(DSI+0xa0)=5;
 MAIL(0)=REG(DSI+0x44);MAIL(1)=REG(DSI+0x58);MAIL(2)=REG(DSI+0xa0);MAIL(4)=0x1234;
#endif
 for(;;)__asm volatile("nop");
}
