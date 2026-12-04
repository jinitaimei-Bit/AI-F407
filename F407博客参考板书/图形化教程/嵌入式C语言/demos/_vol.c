#include <stdint.h>
/* 版本 A：没有 volatile —— 编译器把读操作提到循环外，-O2 下变成死循环 */
int wait_a(volatile uint32_t *ignored, const uint32_t *flag)
{
    (void)ignored;
    while (*flag == 0u) { }
    return 1;
}
/* 版本 B：加了 volatile —— 每一轮都真的去读 */
int wait_b(const volatile uint32_t *flag)
{
    while (*flag == 0u) { }
    return 1;
}
