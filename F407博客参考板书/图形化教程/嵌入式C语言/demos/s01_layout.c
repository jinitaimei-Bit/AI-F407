#include <stdio.h>
#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t a;
    uint32_t b;
    uint32_t c;
} Demo_t;

int main(void)
{
    Demo_t d = { 0x11u, 0x22u, 0x33u };

    printf("sizeof(Demo_t) = %zu bytes\n", sizeof d);
    printf("%-6s %-8s %-12s %-10s %s\n", "member", "offset", "address", "value", "gap to next");
    printf("%-6s %-8zu %-12p 0x%08X   %ld\n", "a", offsetof(Demo_t, a), (void *)&d.a, d.a,
           (long)((char *)&d.b - (char *)&d.a));
    printf("%-6s %-8zu %-12p 0x%08X   %ld\n", "b", offsetof(Demo_t, b), (void *)&d.b, d.b,
           (long)((char *)&d.c - (char *)&d.b));
    printf("%-6s %-8zu %-12p 0x%08X   -\n", "c", offsetof(Demo_t, c), (void *)&d.c, d.c);

    printf("\nthe struct is ONE contiguous block; members are just views at fixed offsets:\n");
    uint8_t *raw = (uint8_t *)&d;
    for (size_t i = 0; i < sizeof d; i++)
        printf("%02X%s", raw[i], (i % 4 == 3) ? ((i == 3) ? "  |  " : (i == 7 ? "  |  " : " ")) : " ");
    printf("\n  (little-endian: each 4-byte word prints low byte first)\n");
    return 0;
}
