#include <stdio.h>
#include <stdint.h>
#include <string.h>

typedef struct { uint16_t x; uint16_t y; uint8_t press; } point_t;

static int point_eq(point_t a, point_t b)          /* 逐成员比 */
{
    return a.x == b.x && a.y == b.y && a.press == b.press;
}

int main(void)
{
    point_t a = { 10, 20, 1 };
    point_t b = { 10, 20, 1 };

    b = a;                                          /* 赋值是合法的：整块拷贝 */
    printf("after b = a : b = {%u,%u,%u}\n", b.x, b.y, b.press);
    printf("b == a is NOT legal C; use a helper:\n");
    printf("  point_eq(a,b) = %d\n", point_eq(a, b));
    printf("  memcmp(&a,&b,sizeof a) = %d\n", memcmp(&a, &b, sizeof a) == 0);
    printf("  caveat: memcmp also compares padding bytes, so member-wise is safer.\n");

    b.x = 11;
    printf("after b.x = 11 : point_eq = %d\n", point_eq(a, b));

    printf("\nan array of structs, and a struct of arrays:\n");
    point_t keys[3] = { {1,1,0}, {2,2,0}, {3,3,0} };
    keys[2].press = 1;
    for (int i = 0; i < 3; i++)
        printf("  keys[%d] = (%u,%u) press=%u\n", i, keys[i].x, keys[i].y, keys[i].press);

    typedef struct { uint8_t press[3]; } keybank_t;
    keybank_t kb = { { 0, 0, 1 } };
    printf("  kb.press[2] = %u   <- struct of arrays: one register-sized block per field\n",
           kb.press[2]);
    return 0;
}
