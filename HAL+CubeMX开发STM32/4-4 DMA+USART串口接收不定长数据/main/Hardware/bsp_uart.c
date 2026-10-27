#include "bsp_uart.h"
#include "usart.h"
#include <string.h>

uint8_t receive_data[50] = {0};

static uint8_t transmit_data[50] = {0};
static volatile uint8_t uart_tx_busy = 0;

/*
 * 串口DMA接收不定长数据（空闲中断）
 * Size：本次收到的字节数
*/
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
  if(huart == &huart1)
  {
    if((Size >= 2U) &&
       ((receive_data[1] == '0') || (receive_data[1] == '1')))
    {
      GPIO_PinState state = (receive_data[1] == '0') ? GPIO_PIN_RESET : GPIO_PIN_SET;

      if(receive_data[0] == '0')
      {
        HAL_GPIO_WritePin(GPIOF, LED1_Pin, state);
      }
      else if(receive_data[0] == '1')
      {
        HAL_GPIO_WritePin(GPIOF, LED2_Pin, state);
      }
    }

    if((Size > 0U) && (Size <= sizeof(transmit_data)) && (uart_tx_busy == 0U))
    {
      memcpy(transmit_data, receive_data, Size);
      uart_tx_busy = 1U;
      if(HAL_UART_Transmit_DMA(huart, transmit_data, Size) != HAL_OK)
      {
        uart_tx_busy = 0U;
      }
    }

    HAL_UARTEx_ReceiveToIdle_DMA(huart, receive_data, sizeof(receive_data));
    __HAL_DMA_DISABLE_IT(huart->hdmarx, DMA_IT_HT);
  }
}

/*
 * 串口DMA发送完成回调
*/
void HAL_UART_TxCpltCallback(UART_HandleTypeDef *huart)
{
  if(huart == &huart1)
  {
    uart_tx_busy = 0U;
  }
}
