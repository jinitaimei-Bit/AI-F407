#include "usart.h"

uint8_t g_usart_rx_sta = 0;             /* 定义：全工程唯一，真正分配 1 字节 */
static uint8_t s_rx = 0;

void usart_init(uint32_t baud)
{
    g_usart_rx_sta = 0;
    s_rx = 0;
    (void)baud;
}

uint8_t usart_poll_byte(void)
{
    s_rx++;
    g_usart_rx_sta = 1;
    return s_rx;
}
