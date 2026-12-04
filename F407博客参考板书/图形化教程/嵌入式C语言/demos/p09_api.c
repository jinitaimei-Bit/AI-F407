#include <stdint.h>
#include <string.h>

/* 函数签名里只写了“指针”，没写“多大”—— 边界信息在这里丢失 */
void fill(uint8_t *dst, uint8_t n) { memset(dst, 0x5A, n); }

int main(void)
{
    uint8_t buf[4];
    uint8_t mode = 0xEE;
    fill(buf, 9);              /* 调用点写着 9，缓冲区只有 4 */
    return mode;
}
