#include <stdio.h>
#include <stdint.h>

int main(void)
{
    uint32_t data = 0x12345678u;        /* 变量：住在某个地址上的 4 个字节 */
    uint32_t *p   = &data;              /* 指针：里面放的是那个地址，不是数据 */

    printf("data   value = 0x%08lX\n", (unsigned long)data);
    printf("&data  addr  = %p\n", (void *)&data);
    printf("p      addr  = %p   <- p and &data are the same number\n", (void *)p);
    printf("*p     value = 0x%08lX   <- follow p, read what lives there\n", (unsigned long)*p);

    *p = 0xCAFEBABEu;                   /* 通过指针写，写的就是 data 本体 */
    printf("\nafter *p = 0xCAFEBABE:\n");
    printf("data   value = 0x%08lX   <- changed without touching 'data' directly\n",
           (unsigned long)data);

    p = NULL;                           /* 不指向任何人，而不是指向 0 号格子 */
    printf("\np = NULL, p == NULL ? %s\n", p == NULL ? "yes" : "no");
    return 0;
}
