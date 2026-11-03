#include "bsp_uart.h"
#include "string.h"
#include <stdio.h>

static uint8_t rx_data;		//单字节接收Buffer
static char rx_buffer[RX_LINE_MAX];
static uint16_t rx_len = 0;		//接收字节长度,不超过RX_LINE_MAX
static volatile uint8_t rx_flag = 0;		//标志位
static UART_HandleTypeDef *huart_uart1;

/*
 * @初始化串口函数（中断版）
 */
void UART_Init(UART_HandleTypeDef *huart)
{
	huart_uart1 = huart;
	
	HAL_UART_Receive_IT(huart_uart1, &rx_data, 1); 	//注意这里的rx_data需要的是地址,同时最后一位是接收长度（单字节）
}

/*
 * @中断服务函数
 */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
	if(huart->Instance == USART1)
	{
		if(!rx_flag) //还没有到数据的最后，继续执行下面的代码
		{
			if(rx_data == '\r' || rx_data == '\n')
			{
				if(rx_len > 0) //必须判断长度是否大于0，即是否接到有效数据
				{
					rx_buffer[rx_len] = '\n';
					rx_flag = 1;
					rx_len = 0;
				}
			}
			else if(rx_len < RX_LINE_MAX - 1) //需要留一个字节给'\n'，即rx_buffer[rx_len]=rx_buffer[RX_LINE_MAX - 1] 
			{
				rx_buffer[rx_len++] = (char)rx_data;
			}
			else 	
			{
				rx_len = 0;
			}
		}
		HAL_UART_Receive_IT(huart, &rx_data, 1);
	}
}

/*
 * @主循环接口函数
 */
uint8_t UART_ReadCmd(uint8_t *cmd_buf)
{
	if(rx_flag)
	{
		__disable_irq();
		memcpy(cmd_buf, rx_buffer, RX_LINE_MAX);
		rx_flag = 0;
		__enable_irq();
		return 1;
	}
	return 0;
}

/*
 * @函数：printf重定向
 */
int fputc(int ch, FILE *f)
{
	uint8_t Serial_data = (uint8_t)ch;
	(void)f;
	
	if(huart_uart1 == NULL)
	{
		return ch;
	}
	
	if(Serial_data == '\n')
	{
		uint8_t Serial_cr = '\r';
		HAL_UART_Transmit(huart_uart1, &Serial_cr, 1, HAL_MAX_DELAY);
	}
	
	HAL_UART_Transmit(huart_uart1, &Serial_data, 1, HAL_MAX_DELAY);
}

