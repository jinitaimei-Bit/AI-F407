#include <stdio.h>
#include <stdint.h>

typedef struct { uint32_t w[8]; } big_t;      /* 32 字节 */

int main(void)
{
    uint8_t  *p8;
    uint16_t *p16;
    uint32_t *p32;
    double   *pd;
    big_t    *pb;

    printf("sizeof(pointer)  -- how much room the address itself needs\n");
    printf("  uint8_t  * : %zu\n", sizeof p8);
    printf("  uint16_t * : %zu\n", sizeof p16);
    printf("  uint32_t * : %zu\n", sizeof p32);
    printf("  double   * : %zu\n", sizeof pd);
    printf("  big_t    * : %zu\n", sizeof pb);

    printf("\nsizeof(*pointer) -- how much room the thing pointed at needs\n");
    printf("  uint8_t  * : %zu\n", sizeof *p8);
    printf("  uint16_t * : %zu\n", sizeof *p16);
    printf("  uint32_t * : %zu\n", sizeof *p32);
    printf("  double   * : %zu\n", sizeof *pd);
    printf("  big_t    * : %zu\n", sizeof *pb);

    printf("\n=> on this 64-bit build every pointer is 8 bytes, no matter the type.\n");
    printf("=> on STM32F407 (32-bit, ARM) every pointer is 4 bytes.\n");
    printf("   The type does NOT size the pointer; it sizes the STEP and the READ.\n");
    return 0;
}
