#include "bsp_uart.h"
#include "usart.h"

uint8_t re_data[64] = {0};
volatile uint16_t re_length = 0;

/*
 *@用于接收不定长中断函数
*/
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
  if(huart == &huart1)
  {
    re_length = Size;

    HAL_UARTEx_ReceiveToIdle_DMA(huart, re_data, sizeof(re_data));
    __HAL_DMA_DISABLE_IT(huart->hdmarx, DMA_IT_HT);			//关闭DMA传输过半中断
  }
}
