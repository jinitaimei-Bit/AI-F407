#ifndef __BSP_UART_H__
#define __BSP_UART_H__

#include "main.h"

#define RX_LINE_MAX 64 

void UART_Init(UART_HandleTypeDef *huart);

uint8_t UART_ReadCmd(uint8_t *cmd_buf);

int Serial_Printf(UART_HandleTypeDef *huart, const char *fmt, ...);


#endif

