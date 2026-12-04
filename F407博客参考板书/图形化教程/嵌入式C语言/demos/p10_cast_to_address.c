#include <stdio.h>
#include <stdint.h>

int main(void)
{
    volatile uint32_t scratch = 0;

    printf("step 0  the number itself          : 0x%08lX\n", (unsigned long)0x40010800u);
    printf("step 1  (uint32_t *)  says: treat it as an address of a uint32_t\n");
    printf("        on a real chip this is GPIOA base; here we borrow a variable\n");

    uint32_t        *n  = (uint32_t *)&scratch;          /* 地址 -> 指针 */
    printf("step 2  pointer value              : %p\n", (void *)n);
    printf("step 3  *  dereferences: read/write the 4 bytes there\n");
    *n = 0xCAFEu;
    printf("        scratch          = 0x%08lX\n", (unsigned long)scratch);

    volatile uint32_t *v = (volatile uint32_t *)&scratch; /* volatile 版：不许缓存 */
    printf("step 4  volatile qualified pointer : %p\n", (void *)v);
    *v = 0x00000020u;
    printf("        scratch          = 0x%08lX\n", (unsigned long)scratch);

    printf("\nso  *(volatile uint32_t *)0x40010800 = 0x20u;  means exactly:\n");
    printf("  take the number 0x40010800, call it a uint32_t address, don't cache it, write 0x20 there.\n");
    return 0;
}
