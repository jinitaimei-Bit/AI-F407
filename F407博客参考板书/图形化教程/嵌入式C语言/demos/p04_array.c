#include <stdio.h>
#include <stdint.h>

int main(void)
{
    uint8_t buf[8] = { 10, 20, 30, 40, 50, 60, 70, 80 };
    uint8_t *p = buf;

    printf("four spellings, one byte:\n");
    printf("  buf[3]      = %u\n", buf[3]);
    printf("  *(buf + 3)  = %u\n", *(buf + 3));
    printf("  p[3]        = %u\n", p[3]);
    printf("  3[p]        = %u   <- a[i] is just *(a+i), and + is commutative\n", 3[p]);

    printf("\nwhere they are NOT the same:\n");
    printf("  sizeof buf  = %zu   (the whole array: 8 bytes)\n", sizeof buf);
    printf("  sizeof p    = %zu   (one pointer; on STM32F407 this is 4)\n", sizeof p);
    printf("  sizeof *p   = %zu   (one element)\n", sizeof *p);

    printf("\nthe array name is not a pointer VARIABLE, so it cannot be reassigned:\n");
    printf("  buf + 1  = +0x%02lX byte   (buf decayed to uint8_t *)\n",
           (unsigned long)((char *)(buf + 1) - (char *)buf));
    printf("  &buf + 1 = +0x%02lX bytes  (&buf has type uint8_t (*)[8], it skips the array)\n",
           (unsigned long)((char *)(&buf + 1) - (char *)buf));

    printf("\na pointer in the middle can look backwards and still be in range:\n");
    uint8_t *mid = &buf[4];
    printf("  mid = &buf[4];  mid[-1] = %u, mid[0] = %u, mid[1] = %u\n", mid[-1], mid[0], mid[1]);
    printf("  mid - buf = %ld  (pointer difference is counted in ELEMENTS, not bytes)\n",
           (long)(mid - buf));
    return 0;
}
