#include <stdio.h>
#include <stdint.h>
#include <limits.h>

int main(void)
{
    /* C 标准只规定“至少多少位”，没规定具体是多少 */
    printf("== what the compiler on THIS machine chose ==\n");
    printf("CHAR_BIT   = %d bits\n", CHAR_BIT);
    printf("sizeof(char)          = %zu byte(s)\n", sizeof(char));
    printf("sizeof(short)         = %zu byte(s)\n", sizeof(short));
    printf("sizeof(int)           = %zu byte(s)\n", sizeof(int));
    printf("sizeof(long)          = %zu byte(s)\n", sizeof(long));
    printf("sizeof(long long)     = %zu byte(s)\n", sizeof(long long));
    printf("sizeof(void *)        = %zu byte(s)\n", sizeof(void *));

    printf("\n== the fixed-width aliases from stdint.h ==\n");
    printf("sizeof(uint8_t)  = %zu   range 0..%u\n",  sizeof(uint8_t),  UINT8_MAX);
    printf("sizeof(uint16_t) = %zu   range 0..%u\n",  sizeof(uint16_t), UINT16_MAX);
    printf("sizeof(uint32_t) = %zu   range 0..%lu\n", sizeof(uint32_t), (unsigned long)UINT32_MAX);
    printf("sizeof(int32_t)  = %zu   range %ld..%ld\n",
           sizeof(int32_t), (long)INT32_MIN, (long)INT32_MAX);

    printf("\n== one value, two 'int' sizes would disagree ==\n");
    uint32_t reg = 0x40010800u;      /* 一个外设地址，恰好放得进 32 位 */
    printf("uint32_t reg = 0x%08lX\n", (unsigned long)reg);
    printf("if int were 16-bit, 0x40010800 would NOT fit in it.\n");
    return 0;
}
