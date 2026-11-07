#ifndef __BSP_UART_H__
#define __BSP_UART_H__

#include "main.h"

/*
 * 一行命令的最大长度（含结尾的 '\0'）。
 * main.c 里的 my_cmd 也是按这个大小定义的，两边必须一致。
 */
#define RX_LINE_MAX 64

/*
 * @初始化串口（DMA 接收 + 空闲中断）
 * @注意: 必须先执行 MX_USART1_UART_Init()，DMA 通道是在 MspInit 里挂上去的
 */
void UART_Init(UART_HandleTypeDef *huart);

/*
 * @主循环接口：取一帧命令
 * @param cmd_buf : 调用者提供的缓冲区，长度至少 RX_LINE_MAX
 * @retval 1 = 取到一帧（cmd_buf 已补好 '\0'，可以直接当字符串用）；0 = 还没有
 */
uint8_t UART_ReadCmd(uint8_t *cmd_buf);

/*
 * @用 DMA 发送一段数据（发完才返回）
 */
HAL_StatusTypeDef UART_SendData(UART_HandleTypeDef *huart, const uint8_t *data, uint16_t len);

/*
 * @用 DMA 发送一个字符串（以 '\0' 结尾）
 */
HAL_StatusTypeDef UART_SendString(UART_HandleTypeDef *huart, const char *str);

/*
 * @串口格式化打印（用 DMA 发送）
 * @retval 实际发送的字节数；<0 表示失败
 * @注意 换行要自己写 "\r\n"，这里不帮你转换
 */
int Serial_Printf(UART_HandleTypeDef *huart, const char *fmt, ...);


#endif
