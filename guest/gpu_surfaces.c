#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
#define GPU 0x40090000u
void reset_handler(void);
void fault(void);
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16] = {
 [0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,
 [4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault
};
void fault(void) { MAIL(12)=0x4641554cu;for(;;)__asm volatile("nop"); }
void reset_handler(void) {
 for(unsigned i=0;i<14;i++)MAIL(i)=0;
#ifdef UNKNOWN_STATUS
 MAIL(0)=REG(GPU+0xb0);
#elif defined(UNWRITTEN)
 MAIL(0)=REG(GPU);
#elif defined(BAD_BASE)
 REG(GPU)=0x20000101;
#else
 for(unsigned i=0;i<4;i++) {
   REG(GPU+16*i)=0x20000100u+i*64u;
   REG(GPU+16*i+4)= i==2 ? 0x0401fff4u : 0x0400000cu;
   REG(GPU+16*i+8)=0x00030004u;
 }
 for(unsigned i=0;i<4;i++)
   for(unsigned j=0;j<3;j++)MAIL(3*i+j)=REG(GPU+16*i+4*j);
 MAIL(13)=0x1234;
#endif
 for(;;)__asm volatile("nop");
}
