#include <stdio.h>

int main(void)
{
    int a = 1, b = 2;

    const int *pc  = &a;      /* 指向“常量 int”：可换指向，不可改内容 */
    int *const  cp = &a;      /* 指针本身是常量：可改内容，不可换指向 */
    const int *const cc = &b; /* 两头都锁死 */

    *cp = 100;
    printf("*cp = 100      -> a = %d        (content writable)\n", a);

    pc = &b;
    printf("pc = &b        -> *pc = %d      (target switchable)\n", *pc);

    printf("*cc = %d         (readable; *cc=5 and cc=&a are both errors)\n", *cc);

    printf("\nread a declaration right-to-left, starting at the name:\n");
    printf("  const int *pc  :  pc is a pointer to a const int   -> the DATA is protected\n");
    printf("  int *const  cp :  cp is a const pointer to int      -> the ADDRESS is protected\n");
    printf("\nwhy embedded cares: a register base must never move, so it is written\n");
    printf("  volatile uint32_t *const REG = (volatile uint32_t *)0x40010800;\n");
    return 0;
}
