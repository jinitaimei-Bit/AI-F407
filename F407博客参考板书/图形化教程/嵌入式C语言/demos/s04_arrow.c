#include <stdio.h>
#include <stdint.h>

typedef struct {
    uint32_t id;
    uint16_t adc;
    uint8_t  ch;
} Sample_t;

int main(void)
{
    Sample_t s = { 1u, 2048u, 3u };
    Sample_t *p = &s;

    printf("(*p).adc = %u      <- parentheses required, . binds tighter than *\n", (*p).adc);
    printf("p->adc   = %u      <- the spelling everybody uses\n", p->adc);

    p->adc = 4095;
    printf("after p->adc = 4095 : s.adc = %u   (same object)\n", s.adc);

    printf("\nwalking an array of structs with a pointer:\n");
    Sample_t log[3] = { {10, 100, 0}, {11, 200, 1}, {12, 300, 2} };
    for (Sample_t *q = log; q < log + 3; q++)      /* q++ steps sizeof(Sample_t) */
        printf("  id=%3u adc=%3u ch=%u   at %p\n", q->id, q->adc, q->ch, (void *)q);
    printf("  step = %zu bytes per element\n", sizeof(Sample_t));

    printf("\nnested access chains are read left to right:\n");
    struct { Sample_t first; Sample_t *cursor; } bank = { {1,1,1}, &log[2] };
    printf("  bank.cursor->adc = %u\n", bank.cursor->adc);
    return 0;
}
