#include <stdio.h>
#include <stdint.h>

static uint8_t *make_bad(void)
{
    uint8_t local = 0x42;                 /* 局部变量：函数一返回，这块栈内存就作废 */
    return &local;                        /* -Wall: function returns address of local variable */
}

int main(void)
{
    uint8_t *p = make_bad();
    printf("p = %p   (the frame it points into is already dead)\n", (void *)p);
    fflush(stdout);                       /* 先把这行推出去，再去看那个值 */
    printf("*p = 0x%02X\n", *p);
    fflush(stdout);
    printf("if you reach this line, the read happened to be harmless this run\n");
    return 0;
}
