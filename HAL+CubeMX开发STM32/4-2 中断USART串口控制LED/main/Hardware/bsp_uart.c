#include "bsp_uart.h"
#include "string.h"

static uint8_t rx_data[2];			//接收buffer(缓冲区)
static uint8_t cmd[2];					//命令buffer(用于接收rx_data里面的数据，放止发送过快导致数据覆盖)
static volatile uint8_t cmd_flag = 0;	//状态标志位
static UART_HandleTypeDef *huart_uart1;	//串口句柄

/*
 *----初始化模块----
 */
void UART_Init(UART_HandleTypeDef *huart)
{
	huart_uart1 = huart;
	
	HAL_UART_Receive_IT(huart_uart1, rx_data, 2);
}

/*
 * @中断回调函数
 */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
	if(huart->Instance == USART1)
	{
		if(!cmd_flag) //上一帧还没取走，不进入拷贝
		{
			memcpy(cmd, rx_data, 2);	//这里是把rx_data的数据存储在cmd里面，放止rx_data接收过快导致数据覆盖
			cmd_flag = 1;
			HAL_UART_Receive_IT(huart, rx_data, 2);	//这里接收数组是rx_data，cmd是用来存储的
		}
	}
}

/*
 * @主循环读取的接口
 */
uint8_t UART_ReadCmd(uint8_t *cmd_buf)
{
	if(cmd_flag)
	{
		__disable_irq(); //关掉所有中断，防止数据被覆盖
		cmd_buf[0] = cmd[0];
		cmd_buf[1] = cmd[1];
		cmd_flag = 0;
		__enable_irq();
		return 1;	//读取到数据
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

/*
 * @串口格式化打印
 * @param huart : 目标串口句柄
 * @param fmt   : 格式化字符串，用法同 printf
 * @retval      : 实际发送的字节数；<0 表示格式化失败或串口无效
 */
int Serial_Printf(UART_HandleTypeDef *huart, const char *fmt, ...)
{
	char buf[SERIAL_PRINTF_BUF_SIZE];
	va_list ap;
	int len;
	int sent = 0;
	
	if(huart == NULL || fmt == NULL)
	{
		return -1;
	}
	
	va_start(ap, fmt);
	len = vsnprintf(buf, sizeof(buf), fmt, ap);
	va_end(ap);
	
	if(len < 0)
	{
		return -1;
	}
	
	if(len >= (int)sizeof(buf))
	{
		len = (int)sizeof(buf) - 1;
	}
	
	if(len == 0)
	{
		return 0;
	}
	
	for(int i = 0; i < len; i++)
	{
		if(buf[i] == '\n')
		{
			uint8_t cr = '\r';
			if(HAL_UART_Transmit(huart, &cr, 1, HAL_MAX_DELAY) != HAL_OK)
			{
				return sent;
			}
			sent++;
		}
		
		if(HAL_UART_Transmit(huart, (uint8_t *)&buf[i], 1, HAL_MAX_DELAY) != HAL_OK)
		{
			return sent;
		}
		sent++;
	}
	
	return sent;
}

