#include <stdio.h>
#include <stdint.h>

int main(void)
{
    int16_t n = -5;                  /* 负数在机器里以补码存放 */
    uint16_t raw = (uint16_t)n;      /* 不改变位，只换个看法 */

    printf("int16_t n = -5 is stored as bits:\n");
    for (int i = 15; i >= 0; i--) {
        putchar(((raw >> i) & 1u) ? '1' : '0');
        if (i % 4 == 0 && i != 0) putchar(' ');
    }
    printf("   = 0x%04X\n", raw);

    printf("\nsign-magnitude : 1000 0000 0000 0101\n");
    printf("one's complement: 1111 1111 1111 1010\n");
    printf("two's complement: 1111 1111 1111 1011  <-- what the machine keeps\n");

    printf("\nwhy unsigned for bit work: >> on signed copies the sign bit\n");
    int32_t  s = -1;
    uint32_t u = 0xFFFFFFFFu;
    printf("(-1 >> 8)   = 0x%08lX   (arithmetic shift, sign bits filled)\n",
           (unsigned long)(uint32_t)(s >> 8));
    printf("(0xFFFFFFFFu >> 8) = 0x%08lX   (logical shift, zeros filled)\n",
           (unsigned long)(u >> 8));
    return 0;
}
