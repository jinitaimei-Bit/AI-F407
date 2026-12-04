#include <stdio.h>
#include <stdint.h>
#include <string.h>

/* 三种“不悬空”的写法 */
static uint8_t g_pool[8];                     /* ① 静态期：生命周期 = 整个程序 */

static uint8_t by_value(void) { return 0x42; }             /* ② 直接返回值 */
static void    fill(uint8_t *out, size_t n) {              /* ③ 调用者提供内存 */
    memset(out, 0x5A, n);
}

int main(void)
{
    printf("by_value()      = 0x%02X\n", by_value());

    uint8_t local[4];
    fill(local, sizeof local);
    printf("fill(local, 4)  = %02X %02X %02X %02X\n", local[0], local[1], local[2], local[3]);

    uint8_t *p = g_pool;                       /* 指向已存在的内存，才谈得上解引用 */
    p[0] = 0x99;
    printf("g_pool[0]       = 0x%02X\n", g_pool[0]);

    /* 空指针检查：在单片机上 *NULL 通常是 HardFault，不是“读 0 号格子” */
    uint8_t *q = NULL;
    if (q != NULL) { *q = 0x55; }
    else           { printf("q is NULL, deref refused\n"); }
    return 0;
}
