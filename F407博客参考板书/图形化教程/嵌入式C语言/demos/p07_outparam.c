#include <stdio.h>
#include <stdint.h>

typedef enum { OK = 0, ERR_PARAM = 1 } status_t;

/* 嵌入式最常见的“双通道返回”：返回值给状态，结果从指针带出去 */
static status_t adc_read(uint8_t ch, uint16_t *out)
{
    if (out == NULL) return ERR_PARAM;
    if (ch > 5)      return ERR_PARAM;
    *out = (uint16_t)(ch * 512u + 33u);
    return OK;
}

int main(void)
{
    uint16_t value = 0;
    for (uint8_t ch = 0; ch < 6; ch++) {
        status_t st = adc_read(ch, &value);
        if (st == OK) printf("ch%u -> %4u\n", ch, value);
        else          printf("ch%u -> ERROR %d\n", ch, st);
    }

    printf("\npassing NULL is refused, not crashed:\n");
    printf("  adc_read(0, NULL) = %d (ERR_PARAM)\n", adc_read(0, NULL));

    printf("\nif you pass the VALUE instead of the address, nothing comes back:\n");
    uint16_t copy = 0;
    adc_read(1, &copy);
    printf("  with &copy : copy = %u\n", copy);
    return 0;
}
