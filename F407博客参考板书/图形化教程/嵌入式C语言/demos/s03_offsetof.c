#include <stdio.h>
#include <stdint.h>
#include <stddef.h>

/* STM32F103 GPIO 的 7 个寄存器，手册给的偏移就是 0x00..0x18 */
typedef struct {
    volatile uint32_t CRL;
    volatile uint32_t CRH;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
    volatile uint32_t BSRR;
    volatile uint32_t BRR;
    volatile uint32_t LCKR;
} GPIO_TypeDef;

int main(void)
{
    printf("sizeof(GPIO_TypeDef) = %zu bytes = %zu registers\n",
           sizeof(GPIO_TypeDef), sizeof(GPIO_TypeDef) / sizeof(uint32_t));

    const uint32_t manual[] = { 0x00, 0x04, 0x08, 0x0C, 0x10, 0x14, 0x18 };
    const char *names[] = { "CRL", "CRH", "IDR", "ODR", "BSRR", "BRR", "LCKR" };

    printf("\n%-6s %-14s %-14s %s\n", "reg", "manual offset", "offsetof()", "match");
    size_t offs[7] = {
        offsetof(GPIO_TypeDef, CRL), offsetof(GPIO_TypeDef, CRH),
        offsetof(GPIO_TypeDef, IDR), offsetof(GPIO_TypeDef, ODR),
        offsetof(GPIO_TypeDef, BSRR), offsetof(GPIO_TypeDef, BRR),
        offsetof(GPIO_TypeDef, LCKR)
    };
    int all_ok = 1;
    for (int i = 0; i < 7; i++) {
        int ok = (offs[i] == manual[i]);
        if (!ok) all_ok = 0;
        printf("%-6s 0x%08lX      %2zu (0x%02lX)     %s\n",
               names[i], (unsigned long)manual[i], offs[i], (unsigned long)offs[i],
               ok ? "OK" : "MISMATCH");
    }
    printf("\n%s\n", all_ok ? "=> this struct is safe to lay over the peripheral base address."
                            : "=> do NOT use this struct, the layout is wrong.");
    return 0;
}
