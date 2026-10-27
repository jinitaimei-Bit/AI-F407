#ifndef __BSP_UART_H__
#define __BSP_UART_H__

#include "main.h"

#define RX_BUFFER_SIZE 100


typedef struct
{
	uint8_t  rx_buf[RX_BUFFER_SIZE];
	uint16_t rx_len;
	uint8_t  rx_flag;
} UART_RxBuffer_t;

extern UART_RxBuffer_t g_uart1_rx;

void UART_Init(UART_HandleTypeDef *huart);

void Printf(UART_HandleTypeDef * huart, const char *format, ...);

void UART_CommandHandler(UART_HandleTypeDef *huart, uint8_t *rx_data, uint16_t rx_len);



#endif

