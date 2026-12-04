#include <stdio.h>
#include <stdint.h>

#define SET_BIT(reg, bit)    do { (reg) |=  (1u << (bit)); } while (0)
#define CLR_BIT(reg, bit)    do { (reg) &= ~(1u << (bit)); } while (0)
#define TOGGLE_BIT(reg, bit) do { (reg) ^=  (1u << (bit)); } while (0)
#define GET_BIT(reg, bit)    ((((reg) >> (bit)) & 1u))      /* 表达式型宏：整体加括号 */
#define SQUARE(x)            ((x) * (x))

int main(void)
{
    uint32_t r = 0;
    SET_BIT(r, 5);      printf("after SET     : 0x%08lX\n", (unsigned long)r);
    SET_BIT(r, 9);      printf("after SET bit9: 0x%08lX\n", (unsigned long)r);
    printf("GET_BIT(r,9)= %u\n", (unsigned)GET_BIT(r, 9));
    TOGGLE_BIT(r, 5);   printf("after TOGGLE  : 0x%08lX\n", (unsigned long)r);
    CLR_BIT(r, 9);      printf("after CLR     : 0x%08lX\n", (unsigned long)r);

    printf("\n-- the one thing parentheses cannot fix: side effects --\n");
    int i = 3;
    printf("SQUARE(i++) expands to ((i++) * (i++)) -- i++ runs TWICE\n");
    int v = SQUARE(i++);
    printf("  result = %d, i is now %d   (a function would have left i == 4)\n", v, i);

    int j = 3;
    printf("as a real function:  square(3) with j++ -> j becomes 4 only\n");
    return 0;
}
