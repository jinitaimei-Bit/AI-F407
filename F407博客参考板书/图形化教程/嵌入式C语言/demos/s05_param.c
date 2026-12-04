#include <stdio.h>
#include <stdint.h>

typedef struct { uint32_t w[16]; } big_t;                 /* 64 字节 */

static void by_value(big_t b)   { b.w[0] = 0xDEADu; }     /* 收到的是副本 */
static void by_pointer(big_t *b){ b->w[0] = 0xDEADu; }    /* 收到的是地址 */
static void by_const_ref(const big_t *b)
{
    printf("  by_const_ref: read w[0]=0x%08X, argument itself is only %zu bytes\n",
           b->w[0], sizeof(b));
}

int main(void)
{
    printf("sizeof(big_t)   = %zu bytes   (what a by-value call must copy)\n", sizeof(big_t));
    printf("sizeof(big_t *) = %zu bytes   (what a by-pointer call copies)\n", sizeof(big_t *));

    big_t x = { { 0 } };

    by_value(x);
    printf("\nafter by_value(x)    : x.w[0] = 0x%08X   <- caller untouched\n", x.w[0]);

    by_pointer(&x);
    printf("after by_pointer(&x) : x.w[0] = 0x%08X   <- changed\n", x.w[0]);

    by_const_ref(&x);

    printf("\nfor a single byte the rule flips -- pass by value:\n");
    uint8_t b = 7;
    printf("  sizeof(uint8_t) = %zu, sizeof(uint8_t *) = %zu\n", sizeof b, sizeof(uint8_t *));
    return 0;
}
