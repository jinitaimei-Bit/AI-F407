#ifndef __BSP_UART_H__
#define __BSP_UART_H__

#include "main.h"

void UART_Init(UART_HandleTypeDef *huart); //初始化串口模块

//用于主循环读取数据
uint8_t UART_ReadCmd(uint8_t *cmd_buf);
int Serial_Printf(UART_HandleTypeDef *huart, const char *fmt, ...)；


#endif

