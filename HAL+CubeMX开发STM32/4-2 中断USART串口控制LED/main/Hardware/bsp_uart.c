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
