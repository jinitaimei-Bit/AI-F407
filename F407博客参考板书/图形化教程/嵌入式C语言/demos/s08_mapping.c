#include <stdio.h>
#include <stdint.h>
#include <stddef.h>

typedef struct {
    volatile uint32_t CRL;    /* 0x00 */
    volatile uint32_t CRH;    /* 0x04 */
    volatile uint32_t IDR;    /* 0x08 */
    volatile uint32_t ODR;    /* 0x0C */
    volatile uint32_t BSRR;   /* 0x10 */
    volatile uint32_t BRR;    /* 0x14 */
    volatile uint32_t LCKR;   /* 0x18 */
} GPIO_TypeDef;

/* PC 上没有 0x40010800 这块硬件，用一段普通内存冒充它。
   除了地址不同，下面所有代码在 STM32 上一字不改。 */
static volatile uint32_t fake_gpio_bank[7];
#define GPIOA ((GPIO_TypeDef *)fake_gpio_bank)

int main(void)
{
    printf("GPIOA          = %p\n", (void *)GPIOA);
    printf("fake bank base = %p   (same number -> the struct is laid over it)\n",
           (void *)fake_gpio_bank);
    printf("ODR offset     = %zu (0x%02lX)\n", offsetof(GPIO_TypeDef, ODR),
           (unsigned long)offsetof(GPIO_TypeDef, ODR));
    printf("&GPIOA->ODR    = %p   = base + offset\n", (void *)&GPIOA->ODR);

    printf("\n-- read-modify-write on bit 5 --\n");
    printf("  ODR before   = 0x%08lX\n", (unsigned long)GPIOA->ODR);
    GPIOA->ODR |= (1u << 5);
    printf("  after |=     = 0x%08lX\n", (unsigned long)GPIOA->ODR);
    GPIOA->ODR |= (1u << 9);
    printf("  after bit9   = 0x%08lX\n", (unsigned long)GPIOA->ODR);
    GPIOA->ODR &= ~(1u << 5);
    printf("  after &=~    = 0x%08lX   (bit9 survived: only bit5 was touched)\n",
           (unsigned long)GPIOA->ODR);
    GPIOA->ODR ^= (1u << 9);
    printf("  after ^=     = 0x%08lX\n", (unsigned long)GPIOA->ODR);

    printf("\n-- the whole bank, as one contiguous block --\n");
    const char *n[7] = { "CRL","CRH","IDR","ODR","BSRR","BRR","LCKR" };
    for (int i = 0; i < 7; i++)
        printf("  +0x%02lX %-5s = 0x%08lX\n", (unsigned long)(i * 4), n[i],
               (unsigned long)*(&fake_gpio_bank[0] + i));
    printf("\n  on a real chip, +0x00 is 0x40010800 and ODR lives at 0x4001080C.\n");
    return 0;
}
