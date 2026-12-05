#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
#define TIMER 0x40008800u
void reset_handler(void);
void irq32(void);
void irq40(void);
void fault(void);
__attribute__((section(".vectors"),used,aligned(256)))
const uintptr_t vectors[57] = {
    [0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,
    [2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,
    [5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault,
    [48]=(uintptr_t)irq32,[56]=(uintptr_t)irq40
};
void fault(void) { MAIL(7)=0x4641554cu;for(;;)__asm volatile("nop"); }
void irq32(void) { MAIL(1)++;REG(TIMER+0x108)=1; }
void irq40(void) { MAIL(2)++;REG(TIMER+0x108)=0x100; }
void reset_handler(void) {
    for(unsigned i=0;i<8;i++)MAIL(i)=0;
    REG(0xe000ed08u)=0x438000u;
    __asm volatile("dsb\nisb" ::: "memory");
    MAIL(0)=REG(TIMER);
    REG(0xe000e104u)=0x101;
    REG(TIMER+0x100)=0x101;
    REG(TIMER+0x20)=4;
    MAIL(3)=0x1234;
    while(MAIL(4)<3)MAIL(4)=REG(TIMER+4);
    MAIL(7)=REG(TIMER+0x20);
    for(;;) {
        MAIL(4)=REG(TIMER+4);
        MAIL(5)=REG(TIMER+0x104);
        MAIL(6)=REG(TIMER+0x100);
    }
}
