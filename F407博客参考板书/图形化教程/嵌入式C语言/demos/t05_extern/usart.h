#ifndef _USART_H
#define _USART_H
#include <stdint.h>

extern uint8_t g_usart_rx_sta;          /* 声明：不分配内存，只是“告知有这个东西” */
void usart_init(uint32_t baud);         /* 函数默认外部链接，extern 可省略 */
uint8_t usart_poll_byte(void);
#endif
