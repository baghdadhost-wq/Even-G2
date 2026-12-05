#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define MAIL(i) REG(0x20000000u+4u*(i))
void reset_handler(void);void fault(void);
__attribute__((section(".vectors"),used,aligned(64)))
const uintptr_t vectors[16]={[0]=0x2007fb00u,[1]=(uintptr_t)reset_handler,[2]=(uintptr_t)fault,[3]=(uintptr_t)fault,[4]=(uintptr_t)fault,[5]=(uintptr_t)fault,[6]=(uintptr_t)fault,[7]=(uintptr_t)fault};
void fault(void){MAIL(8)=0x4641554c;for(;;)__asm volatile("nop");}
void reset_handler(void){
 const uint32_t a[]={0x100,0x3fffc,0x20000200,0x2007fffc};
 for(unsigned i=0;i<10;i++)MAIL(i)=0;
 for(unsigned i=0;i<4;i++){
  uint32_t b=a[i]+0x10000000u;
  REG(a[i])=0x41u+2*i;MAIL(2*i)=REG(b);
  REG(b)=0x42u+2*i;MAIL(2*i+1)=REG(a[i]);
 }
 MAIL(9)=0x1234;for(;;)__asm volatile("nop");
}
