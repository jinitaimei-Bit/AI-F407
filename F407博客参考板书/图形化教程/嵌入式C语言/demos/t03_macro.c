#include <stdio.h>

#define SQUARE_BAD(x)  x * x                  /* 参数没括号 */
#define SQUARE_OK(x)   ((x) * (x))            /* 参数加括号 */

int main(void)
{
    printf("SQUARE_BAD(2+3) = %d\n", SQUARE_BAD(2 + 3));
    printf("  expands to    : 2 + 3 * 2 + 3 = %d   <- precedence stole the answer\n", 2 + 3 * 2 + 3);
    printf("SQUARE_OK(2+3)  = %d\n", SQUARE_OK(2 + 3));
    printf("  expands to    : ((2 + 3) * (2 + 3)) = %d\n", ((2 + 3) * (2 + 3)));

    printf("\n-- a multi-statement macro inside a bare if, wrapped in do-while --\n");
    int led = 0, log_on = 0;
#define BLINK() do { led = 1; log_on = 1; } while (0)
    if (led == 0)
        BLINK();                               /* the ; belongs to do-while, not to an empty stmt */
    else
        printf("  this else is still matched\n");
    printf("  led=%d log_on=%d\n", led, log_on);

    printf("\n-- the macro is also safe after a label, in a loop, as a single stmt --\n");
    led = 0; log_on = 0;
    for (int i = 0; i < 1; i++)
        BLINK();                               /* still exactly one statement */
    printf("  led=%d log_on=%d\n", led, log_on);
    return 0;
}
