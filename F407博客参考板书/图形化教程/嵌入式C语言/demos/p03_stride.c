#include <stdio.h>
#include <stdint.h>

int main(void)
{
    uint32_t buf[4] = { 0x11u, 0x22u, 0x33u, 0x44u };
    uint32_t *p32 = buf;
    uint8_t  *p8  = (uint8_t *)buf;

    printf("same starting cell, two different types:\n");
    printf("  p32      = %p\n", (void *)p32);
    printf("  p32 + 1  = %p   (step = %ld bytes)\n",
           (void *)(p32 + 1), (long)((char *)(p32 + 1) - (char *)p32));
    printf("  p8       = %p\n", (void *)p8);
    printf("  p8 + 1   = %p   (step = %ld bytes)\n",
           (void *)(p8 + 1), (long)((char *)(p8 + 1) - (char *)p8));

    printf("\nthe compiler turns  p + n  into  (char *)p + n * sizeof(*p)\n");
    for (int n = 0; n <= 3; n++)
        printf("  p32 + %d -> %p   = base + %d * %zu\n",
               n, (void *)(p32 + n), n, sizeof *p32);

    printf("\nwalking a uint32_t array with a uint8_t pointer (little-endian):\n");
    for (int i = 0; i < 8; i++)
        printf("  p8[%d] = 0x%02X%s\n", i, p8[i], (i % 4 == 3) ? "   <- end of word" : "");
    printf("  -> 4 hops of p8 equal 1 hop of p32. Choose the pointer type to match the element.\n");
    return 0;
}
