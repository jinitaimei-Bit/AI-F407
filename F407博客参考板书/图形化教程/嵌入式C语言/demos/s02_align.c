#include <stdio.h>
#include <stdint.h>
#include <stddef.h>

struct S1 { uint8_t  a; uint32_t b; uint8_t c; };                       /* 随手声明 */
struct S2 { uint32_t b; uint8_t  a; uint8_t c; };                       /* 按宽度重排 */
struct S3 { uint8_t  a; uint32_t b; uint8_t c; } __attribute__((packed)); /* 强行紧凑 */

int main(void)
{
    printf("%-28s %6s %4s %4s %4s\n", "layout", "sizeof", "a", "b", "c");
    printf("%-28s %6zu %4zu %4zu %4zu\n", "S1 { u8 a; u32 b; u8 c; }",
           sizeof(struct S1), offsetof(struct S1, a), offsetof(struct S1, b), offsetof(struct S1, c));
    printf("%-28s %6zu %4zu %4zu %4zu\n", "S2 { u32 b; u8 a; u8 c; }",
           sizeof(struct S2), offsetof(struct S2, a), offsetof(struct S2, b), offsetof(struct S2, c));
    printf("%-28s %6zu %4zu %4zu %4zu\n", "S3 same as S1, packed",
           sizeof(struct S3), offsetof(struct S3, a), offsetof(struct S3, b), offsetof(struct S3, c));

    printf("\nwhy S1 is 12 bytes and not 6:\n");
    printf("  a at 0, then 3 padding bytes so b starts on a 4-byte boundary;\n");
    printf("  b at 4, c at 8, then 3 padding bytes at the tail.\n");
    printf("  tail padding exists so that the NEXT element of an array stays aligned:\n");

    struct S1 arr[3];
    printf("  &arr[0]=%p  &arr[1]=%p  stride=%ld\n",
           (void *)&arr[0], (void *)&arr[1], (long)((char *)&arr[1] - (char *)&arr[0]));

    printf("\nmixed widths in a register-like struct: no surprises, all members are uint32_t\n");
    typedef struct { volatile uint32_t r0, r1, r2; } reg3_t;
    printf("  sizeof(reg3_t) = %zu, offsetof(r2) = %zu\n", sizeof(reg3_t), offsetof(reg3_t, r2));

    printf("\nrule of thumb: declare members widest first; never pack a register map.\n");
    return 0;
}
