#include <stdio.h>
#include <stdint.h>

typedef void (*irq_handler_t)(void);

static void irq_tick(void) { printf("    [TIM2 ] tick, toggle LED\n"); }
static void irq_rx(void)   { printf("    [USART] one byte arrived\n"); }
static void irq_key(void)  { printf("    [EXTI ] key pressed\n"); }

/* 中断向量表：下标 = 中断号，内容 = 处理函数的地址。NULL = 没注册 */
static irq_handler_t vector_table[4] = { irq_tick, irq_rx, irq_key, NULL };

static void attach(uint8_t irq, irq_handler_t fn)
{
    if (irq < 4) vector_table[irq] = fn;
}

int main(void)
{
    for (int i = 0; i < 4; i++) {
        printf("IRQ%d handler = %p : ", i, (void *)vector_table[i]);
        if (vector_table[i] != NULL) vector_table[i]();     /* 通过函数指针调用 */
        else                          printf("   (not installed, skipped)\n");
    }

    printf("\nre-install IRQ3 at run time:\n");
    attach(3, irq_tick);
    printf("IRQ3 handler = %p : ", (void *)vector_table[3]);
    vector_table[3]();

    printf("\nthe name of a function IS its address:\n");
    printf("  irq_tick   = %p\n", (void *)irq_tick);
    printf("  &irq_tick  = %p   (same)\n", (void *)&irq_tick);
    return 0;
}
