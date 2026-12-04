/* 只为收集编译器的原话：写法 A 会被 -Wall 抓到，写法 B 不会 */
#include <stdint.h>
#include <stdio.h>
int main(void)
{
    uint8_t buf[4] = { 0 };
    buf[4] = 1;                  /* A: 下标越界，编译器看得见 */
    uint8_t *q = buf;
    q[4] = 2;                    /* B: 同样的越界，编译器看不见 */
    printf("%u %u\n", buf[0], q[0]);
    return 0;
}
