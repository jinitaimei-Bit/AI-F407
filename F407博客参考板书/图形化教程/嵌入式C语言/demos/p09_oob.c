#include <stdio.h>
#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint8_t buf[4];          /* 偏移 0..3 */
    uint8_t mode;            /* 偏移 4 —— 它的邻居 */
} pkt_t;

int main(void)
{
    pkt_t p = { { 0x11, 0x22, 0x33, 0x44 }, 0xEE };

    printf("layout: offsetof(buf)=%zu  offsetof(mode)=%zu  sizeof(pkt_t)=%zu\n",
           offsetof(pkt_t, buf), offsetof(pkt_t, mode), sizeof(pkt_t));
    printf("before: p.mode = 0x%02X\n", p.mode);

    /* 写法 A：直接对数组名越界 —— 编译器看得见下标，当场报警 */
    p.buf[4] = 0x00;
    printf("after A (p.buf[4]): p.mode = 0x%02X\n", p.mode);

    /* 写法 B：数组名先退化成指针 —— 下标不再是常量下标，编译器抓不到 */
    uint8_t *q = p.buf;
    q[4] = 0x77;
    printf("after B (q[4]     ): p.mode = 0x%02X   <- the neighbour is gone\n", p.mode);

    printf("\nB is the shape that survives into real code:\n");
    printf("  void copy(uint8_t *dst, const uint8_t *src, uint8_t n) { for (i<n) dst[i]=src[i]; }\n");
    printf("  inside the function, dst is a pointer: the array size is no longer visible.\n");

    printf("\nthe disciplined version: carry the length with the pointer\n");
    pkt_t q2 = { { 0 }, 0xEE };
    uint8_t *d = q2.buf;
    size_t cap = sizeof q2.buf;
    for (size_t i = 0; i < 6; i++) {
        if (i < cap) d[i] = (uint8_t)(0xA0 + i);
        else         printf("  i=%zu REFUSED (cap=%zu)\n", i, cap);
    }
    printf("  buf = %02X %02X %02X %02X, mode survived = 0x%02X\n",
           q2.buf[0], q2.buf[1], q2.buf[2], q2.buf[3], q2.mode);
    return 0;
}
