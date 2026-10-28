#include "bsp_uart.h"
#include "usart.h"

uint8_t receive_data[64] = {0};
volatile uint16_t receive_length = 0;

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
  if(huart == &huart1)
  {
    receive_length = Size;

    HAL_UARTEx_ReceiveToIdle_DMA(huart, receive_data, sizeof(receive_data));
    __HAL_DMA_DISABLE_IT(huart->hdmarx, DMA_IT_HT);
  }
}
