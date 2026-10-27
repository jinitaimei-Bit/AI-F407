#include "bsp_uart.h"
#include "string.h"
#include "stdio.h"
#include "stdarg.h"

UART_RxBuffer_t g_uart1_rx;

/*
 * 启动串口接收中断
*/
void UART_Init(UART_HandleTypeDef *huart)
{
	HAL_UART_Receive_IT(huart, &g_uart1_rx.rx_buf[0], 1);
	g_uart1_rx.rx_flag = 0;
	g_uart1_rx.rx_len = 0;
}

void Printf(UART_HandleTypeDef *huart, const char *format, ...)
{
	char tx_buffer[100];
	va_list args;
	
	va_start(args, format);
	int len = vsnprintf(tx_buffer, sizeof(tx_buffer), format, args);
	va_end(args);
	
	if(len > 0)
	{
		if(huart->gState == HAL_UART_STATE_READY)
		{
			HAL_UART_Transmit_IT(huart, (uint8_t *)tx_buffer, (uint16_t)len);
		}
	}
}


void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
	if(huart->Instance == USART1)
	{
		if(g_uart1_rx.rx_buf[g_uart1_rx.rx_len] == '\n' || 
			g_uart1_rx.rx_buf[g_uart1_rx.rx_len] == '\r')
		{
			g_uart1_rx.rx_buf[g_uart1_rx.rx_len] = '\n';
			g_uart1_rx.rx_flag = 1;
			
			UART_CommandHandler(huart, g_uart1_rx.rx_buf, g_uart1_rx.rx_len);
			g_uart1_rx.rx_len = 0;
		}
		else
		{
			g_uart1_rx.rx_len++;
			if(g_uart1_rx.rx_len >= RX_BUFFER_SIZE)
			{
				g_uart1_rx.rx_len = 0;
			}
		}
		
		HAL_UART_Receive_IT(huart, &g_uart1_rx.rx_buf[g_uart1_rx.rx_len], 1);
	}
}


void UART_CommandHandler(UART_HandleTypeDef *huart, uint8_t *rx_data, uint16_t rx_len)
{
	char *cmd = (char *)rx_data;
	
	Printf(huart, "RX:%s\r\n", cmd);
	
}

