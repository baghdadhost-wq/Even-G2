#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
#define UART 0x40039000u
void reset_handler(void);
void fault(void);
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16] = {
    [0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,
    [2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,
    [5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault
};
void fault(void) { MAIL(3)=0x4641554cu;for(;;)__asm volatile("nop"); }
void reset_handler(void) {
    for(unsigned i=0;i<7;i++)MAIL(i)=0;
#ifdef NEGATIVE
    MAIL(0)=REG(UART+0x2c);
    MAIL(4)=0xdead;
#else
    MAIL(0)=REG(UART+0x18);
    for(unsigned i=0;i<32;i++)REG(UART)=0x40u+i;
    MAIL(1)=REG(UART+0x18);
    for(unsigned i=0;i<32;i++)if(REG(UART)!=0x900u+i)MAIL(3)++;
    MAIL(2)=REG(UART+0x18);
    MAIL(4)=0x1234;
    while(MAIL(5)!=1)__asm volatile("nop");
    MAIL(6)=REG(UART+0x18);
#endif
    for(;;)__asm volatile("nop");
}
