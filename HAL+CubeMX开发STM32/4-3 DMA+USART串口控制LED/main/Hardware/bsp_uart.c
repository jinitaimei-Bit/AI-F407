#include "bsp_uart.h"

uint8_t receive_data[2];

/*
 * 串口中断实现
*/
//void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
//{
//	if(huart->Instance == USART1)
//	{
//		HAL_UART_Transmit_IT(huart, receive_data, 2);
//		
//		GPIO_PinState state = GPIO_PIN_SET;
//		if(receive_data[1] == '0')
//		{
//			state = GPIO_PIN_RESET;
//		}
//		if(receive_data[0] == '0')
//		{
//			HAL_GPIO_WritePin(GPIOF, LED1_Pin, state);
//		}
//		else if(receive_data[0] == '1')
//		{
//			HAL_GPIO_WritePin(GPIOF, LED2_Pin, state);
//		}
//		 HAL_UART_Receive_IT(huart, receive_data, 2);
//	}
//
//}

/*
 * 串口DMA实现
*/
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
	if(huart->Instance == USART1)
	{
		HAL_UART_Transmit_DMA(huart, receive_data, 2);
		
		GPIO_PinState state = GPIO_PIN_SET;
		if(receive_data[1] == '0')
		{
			state = GPIO_PIN_RESET;
		}
		if(receive_data[0] == '0')
		{
			HAL_GPIO_WritePin(GPIOF, LED1_Pin, state);
		}
		else if(receive_data[0] == '1')
		{
			HAL_GPIO_WritePin(GPIOF, LED2_Pin, state);
		}

		HAL_UART_Receive_DMA(huart, receive_data, 2);
	}
		
}
