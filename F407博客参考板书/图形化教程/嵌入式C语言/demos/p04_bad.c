/* 故意写错，用来收集编译器的原话 */
#include <stdint.h>
int main(void)
{
    uint8_t buf[8] = { 0 };
    buf++;                 /* error: assignment to declaration list */
    (void)buf;
    return 0;
}
