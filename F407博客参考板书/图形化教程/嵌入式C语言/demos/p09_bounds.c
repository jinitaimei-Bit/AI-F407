#include <stdint.h>

uint8_t pool[4];

/* 写法 A：直接用数组名下标 */
int read_direct(void)  { return pool[7]; }

/* 写法 B：先退化成指针再下标 */
int read_via_ptr(void) { uint8_t *q = pool; return q[7]; }
