#include <stdio.h>
#include <stdint.h>
#include <stddef.h>

typedef struct {                        /* 正确：7 个成员，顺序照手册 */
    volatile uint32_t CRL, CRH, IDR, ODR, BSRR, BRR, LCKR;
} good_t;

typedef struct {                        /* 手滑：漏掉了 BSRR */
    volatile uint32_t CRL, CRH, IDR, ODR,      BRR, LCKR;
} bad_t;

int main(void)
{
    printf("%-6s %-9s %-9s %s\n", "reg", "good_t", "bad_t", "consequence");
    printf("CRL    0x%02X     0x%02X     fine\n",
           (unsigned)offsetof(good_t, CRL), (unsigned)offsetof(bad_t, CRL));
    printf("ODR    0x%02X     0x%02X     fine (before the hole)\n",
           (unsigned)offsetof(good_t, ODR), (unsigned)offsetof(bad_t, ODR));
    printf("BSRR   0x%02X     --        no name to write at all\n",
           (unsigned)offsetof(good_t, BSRR));
    printf("BRR    0x%02X     0x%02X     you write BRR, the hardware sees BSRR\n",
           (unsigned)offsetof(good_t, BRR), (unsigned)offsetof(bad_t, BRR));
    printf("LCKR   0x%02X     0x%02X     everything after the hole slid down 4 bytes\n",
           (unsigned)offsetof(good_t, LCKR), (unsigned)offsetof(bad_t, LCKR));

    printf("\nsizeof: good_t = %zu bytes (%zu registers), bad_t = %zu bytes (%zu registers)\n",
           sizeof(good_t), sizeof(good_t) / 4, sizeof(bad_t), sizeof(bad_t) / 4);

    printf("\nwhen the manual has a gap, fill it with a placeholder:\n");
    typedef struct {
        volatile uint32_t CR1;                 /* 0x00 */
        volatile uint32_t CR2;                 /* 0x04 */
        volatile uint32_t RESERVED0[2];        /* 0x08, 0x0C occupy the hole */
        volatile uint32_t SR;                  /* 0x10 */
    } with_gap_t;
    printf("  offsetof(with_gap_t, SR) = %zu (0x%02X)  <- right only because of RESERVED0\n",
           offsetof(with_gap_t, SR), (unsigned)offsetof(with_gap_t, SR));

    typedef struct {
        volatile uint32_t CR1, CR2, SR;        /* 0x10 */
    } no_gap_t;
    printf("  offsetof(no_gap_t, SR)   = %zu (0x%02X)  <- wrong: SR lands on a reserved word\n",
           offsetof(no_gap_t, SR), (unsigned)offsetof(no_gap_t, SR));
    return 0;
}
