#include <stdio.h>

int main(void)
{
    char *s1 = "STM32";            /* 指向一段只读的字符串常量 */
    char  s2[] = "STM32";          /* 自己有一份可写的副本 */

    printf("s1 = %s at %p   (points into the read-only literal pool)\n", s1, (void *)s1);
    printf("s2 = %s at %p   (a real array on the stack)\n", s2, (void *)s2);

    s2[0] = 'X';
    printf("\nafter s2[0] = 'X' : s2 = %s   (legal)\n", s2);
    printf("after s1[0] = 'X'  : NOT done here -- on PC it segfaults,\n");
    printf("                     on STM32 the literal lives in Flash and the write faults.\n");

    printf("\nthe safe spelling is:\n");
    const char *s3 = "STM32";      /* const says out loud that it is read-only */
    printf("  const char *s3 = %s\n", s3);
    return 0;
}
