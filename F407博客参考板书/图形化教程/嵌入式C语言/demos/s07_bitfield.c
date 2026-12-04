#include <stdio.h>
#include <stdint.h>

/* 看起来很像寄存器：CRL 的低 4 位控制第 0 个引脚 */
typedef struct {
    uint32_t MODE0 : 2;
    uint32_t CNF0  : 2;
    uint32_t MODE1 : 2;
    uint32_t CNF1  : 2;
} CRL_bits_t;

int main(void)
{
    CRL_bits_t bf = { 0x3u, 0x0u, 0x1u, 0x2u };
    printf("sizeof(CRL_bits_t) = %zu\n", sizeof(bf));

    uint32_t raw = *(uint32_t *)&bf;                /* 换个角度看同一块内存 */
    printf("as a raw uint32_t  : 0x%08X\n", raw);
    printf("  MODE0 bits 0..1  = %lu\n", (unsigned long)(raw       & 0x3u));
    printf("  CNF0  bits 2..3  = %lu\n", (unsigned long)((raw >> 2) & 0x3u));
    printf("  MODE1 bits 4..5  = %lu\n", (unsigned long)((raw >> 4) & 0x3u));
    printf("  CNF1  bits 6..7  = %lu\n", (unsigned long)((raw >> 6) & 0x3u));

    printf("\nWARNING: the standard does NOT fix the order bit-fields are packed in,\n");
    printf("nor which endianness they start from. Same source, different compiler,\n");
    printf("different layout. That is exactly why ST's headers use masks, not bit-fields:\n");
    printf("  #define GPIO_CRL_MODE0_0   ((uint32_t)0x00000001)   <- portable, readable\n");
    printf("  #define GPIO_CRL_MODE0     ((uint32_t)0x00000003)\n");
    return 0;
}
