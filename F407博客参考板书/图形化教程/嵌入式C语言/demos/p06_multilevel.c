#include <stdio.h>
#include <stdint.h>

static uint8_t pool[4] = { 0xAA, 0xBB, 0xCC, 0xDD };

/* 想改“调用者手里那个指针”，参数就必须是二级指针 */
static void attach(uint8_t **pp)
{
    printf("    inside attach: *pp was %p\n", (void *)*pp);
    *pp = pool;                        /* 这一步真正改的是调用者的 p */
}

/* 如果只传一级，函数里改的只是副本 */
static void attach_wrong(uint8_t *p)
{
    p = pool;                          /* 只改了形参副本 */
}

int main(void)
{
    uint8_t *p = NULL;
    printf("caller before            : p = %p\n", (void *)p);
    attach_wrong(p);
    printf("after attach_wrong(p)    : p = %p   <- unchanged\n", (void *)p);
    attach(&p);
    printf("after attach(&p)         : p = %p   <- now it points at pool\n", (void *)p);
    printf("p[2] = 0x%02X\n", p[2]);

    printf("\nthree levels of the same idea:\n");
    int       v = 7;
    int      *p1 = &v;
    int     **p2 = &p1;
    printf("  v = %d, *p1 = %d, **p2 = %d\n", v, *p1, **p2);
    **p2 = 99;
    printf("  after **p2 = 99 -> v = %d\n", v);
    return 0;
}
