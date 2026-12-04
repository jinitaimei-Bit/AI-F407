#include <stdio.h>
#include <stdint.h>

int main(void)
{
    uint8_t *p = NULL;
    printf("p = %p, about to dereference...\n", (void *)p);
    fflush(stdout);
    *p = 0x55;                            /* PC: 访问违例；STM32: 地址 0 是向量表，写它 -> HardFault */
    printf("you will never see this\n");
    return 0;
}
