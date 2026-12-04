#include <stdio.h>
#include <stdint.h>

/* 打印一个 16 位数的二进制，每 4 位一个空格，方便对眼 */
static void print_bin16(const char *tag, uint16_t v)
{
    printf("%-10s", tag);
    for (int i = 15; i >= 0; i--) {
        putchar(((v >> i) & 1u) ? '1' : '0');
        if (i % 4 == 0 && i != 0) putchar(' ');
    }
    printf("   0x%04X\n", v);
}

int main(void)
{
    uint16_t temp = 0x0033u;         /* 0000 0000 0011 0011 */
    print_bin16("temp", temp);
    print_bin16("mask bit5", (uint16_t)(1u << 5));

    printf("\n-- clear bit5: temp &= ~(1u << 5) --\n");
    print_bin16("  ~(1u<<5)", (uint16_t)~(1u << 5));
    temp &= (uint16_t)~(1u << 5);
    print_bin16("  result", temp);

    printf("\n-- set bit5: temp |= (1u << 5) --\n");
    temp |= (uint16_t)(1u << 5);
    print_bin16("  result", temp);

    printf("\n-- toggle bit5: temp ^= (1u << 5) --\n");
    temp ^= (uint16_t)(1u << 5);
    print_bin16("  result", temp);
    temp ^= (uint16_t)(1u << 5);
    print_bin16("  result", temp);

    printf("\n-- read one bit: (temp >> 5) & 1u --\n");
    printf("bit5 = %u\n", (unsigned)((temp >> 5) & 1u));

    printf("\n-- two-bit field write: clear then set --\n");
    uint32_t cr = 0x77777777u;       /* 配置寄存器 */
    uint32_t mask = 0xFu << 8, val = 0x3u << 8;   /* 第 8~11 位写入 0x3 */
    printf("before  0x%08lX\n", (unsigned long)cr);
    cr = (cr & ~mask) | val;         /* 先清后写，一行搞定 */
    printf("after   0x%08lX\n", (unsigned long)cr);
    return 0;
}
