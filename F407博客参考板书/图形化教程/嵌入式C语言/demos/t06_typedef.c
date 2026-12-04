#include <stdio.h>
#include <stdint.h>

/* ---------- 不用 typedef：每次都要写 struct ---------- */
struct gpio_def {
    volatile uint32_t CRL;
    volatile uint32_t CRH;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
};

/* ---------- 用 typedef：结构体名字直接成为类型名 ---------- */
typedef struct {
    volatile uint32_t CRL;
    volatile uint32_t CRH;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
} GPIO_TypeDef;

/* typedef 也能给“指针类型”起名，这是嵌入式句柄写法的来源 */
typedef volatile uint32_t *reg32_t;
typedef uint8_t byte_t;

int main(void)
{
    struct gpio_def legacy;             /* 必须带 struct 关键字 */
    GPIO_TypeDef    modern;             /* 不用带 */
    legacy.ODR = 1; modern.ODR = 1;

    printf("sizeof(legacy) = %zu, sizeof(modern) = %zu\n", sizeof legacy, sizeof modern);

    uint32_t scratch = 0;
    reg32_t  r = &scratch;              /* r 已经是“指向 volatile uint32_t 的指针”这个类型 */
    *r = 0x20;
    printf("*r via reg32_t = 0x%02lX\n", (unsigned long)scratch);

    byte_t b = 200;                     /* byte_t 就是 uint8_t，改名不改变宽度 */
    printf("sizeof(byte_t) = %zu, b = %u\n", sizeof(byte_t), b);
    return 0;
}
