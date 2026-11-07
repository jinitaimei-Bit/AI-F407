#include "bsp_uart.h"
#include "string.h"
#include <stdio.h>
#include <stdarg.h>

/* ======================= 参数 ======================= */

#define RX_BUF_SIZE			128U	/* DMA 接收缓冲区大小：一帧最多这么多字节 */
#define PRINTF_BUF_SIZE		128U	/* Serial_Printf 一次能格式化的最大长度 */

/* ======================= 接收部分 ======================= */

/*
 * 接收用两块缓冲区：
 *   dma_rx_buf —— DMA 直接把串口数据搬到这里；
 *   frame_buf  —— 一帧的副本，主循环从这里取命令。
 *
 * 为什么不用一块？因为 DMA 一重启就会从 dma_rx_buf 的开头继续写。
 * 中断里先把数据拷成副本，再重启 DMA，主循环就有一份不会被动到的数据，
 * 我们也不用为了等主循环取数据而把接收关掉。
 */
static uint8_t dma_rx_buf[RX_BUF_SIZE];
static uint8_t frame_buf[RX_LINE_MAX];
static volatile uint16_t frame_len = 0;		/* 副本里有几个字节；0 = 没有新数据 */

static UART_HandleTypeDef *huart_uart1;		/* 后面 fputc 要用 */

/* ======================= 发送部分 ======================= */

static volatile uint8_t tx_done = 1;		/* 1 = 上一次 DMA 发送已经结束 */

/* ======================= 接收 ======================= */

/*
 * @初始化串口
 * @说明: HAL_UARTEx_ReceiveToIdle_DMA 一步做完三件事：
 *        1. 启动 DMA，把串口收到的字节自动搬进 dma_rx_buf（CPU 不用管）；
 *        2. 打开 USART1 的空闲中断(IDLE)；
 *        3. 空闲中断的处理写在 HAL_UART_IRQHandler 里，算好长度后
 *           调用下面的 HAL_UARTEx_RxEventCallback。
 *        所以 stm32f4xx_it.c 里的 USART1_IRQHandler 一行都不用改。
 */
void UART_Init(UART_HandleTypeDef *huart)
{
	huart_uart1 = huart;
	
	HAL_UARTEx_ReceiveToIdle_DMA(huart_uart1, dma_rx_buf, RX_BUF_SIZE);
}

/*
 * @接收回调：收到一帧（串口空闲了）或者 DMA 把缓冲区搬满时，HAL 会调用它
 * @param Size : 这一帧有多少字节，HAL 已经帮我们算好了，直接用
 */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
	uint16_t len = Size;

	/* DMA 搬满"一半"时也会进这个回调，但那不是一帧，忽略他 */
	if(HAL_UARTEx_GetRxEventType(huart) == HAL_UART_RXEVENT_HT)
	{
		return;
	}

	/* 一帧太长，只留前面 RX_LINE_MAX-1 个字节（最后一位要给 '\0'） */
	if(len > (uint16_t)(RX_LINE_MAX - 1))
	{
		len = (uint16_t)(RX_LINE_MAX - 1);
	}

	/* 去掉末尾的 '\r' '\n'，回车换行不算命令内容 */
	while((len > 0U) && ((dma_rx_buf[len - 1U] == '\r') || (dma_rx_buf[len - 1U] == '\n')))
	{
		len--;
	}

	/* 空行（比如只发了个回车）直接忽略。frame_len 只在这里更新，
	   主循环看到它不为 0，就知道这份副本已经齐了 */
	if(len > 0U)
	{
		memcpy(frame_buf, dma_rx_buf, len);
		frame_buf[len] = '\0';		/* 补上字符串结尾，主循环里的 strstr 才能用 */
		frame_len = len;
	}

	/* 立刻重新启动接收。DMA 是 Normal 模式，一帧收完就停了 */
	HAL_UARTEx_ReceiveToIdle_DMA(huart, dma_rx_buf, RX_BUF_SIZE);
}

/*
 * @主循环调用：取一帧命令
 */
uint8_t UART_ReadCmd(uint8_t *cmd_buf)
{
	uint16_t len;

	if(cmd_buf == NULL)
	{
		return 0;
	}

	/* 取数据和清标志要放在一起，中间不能让中断插进来 */
	__disable_irq();
	len = frame_len;

	if(len == 0U)
	{
		__enable_irq();
		return 0;
	}

	memcpy(cmd_buf, frame_buf, len + 1U);	/* 连 '\0' 一起拷走 */
	frame_len = 0U;
	__enable_irq();

	return 1;
}

/* ======================= 发送 ======================= */

/*
 * @发送结束回调（HAL 在 USART1 的 TC 中断里调用）
 */
void HAL_UART_TxCpltCallback(UART_HandleTypeDef *huart)
{
	(void)huart;
	tx_done = 1;
}

/*
 * @用 DMA 发送一段数据（发完才返回）
 * @说明: HAL_UART_Transmit_DMA 只是"启动"DMA，函数马上就返回了，
 *        数据还在后台一个字节一个字节往串口搬。所以这里要等 tx_done 置 1，
 *        否则 data 指向的缓冲区可能已经被释放或改写。
 */
HAL_StatusTypeDef UART_SendData(UART_HandleTypeDef *huart, const uint8_t *data, uint16_t len)
{
	if((huart == NULL) || (data == NULL) || (len == 0U))
	{
		return HAL_ERROR;
	}

	tx_done = 0;

	if(HAL_UART_Transmit_DMA(huart, data, len) != HAL_OK)
	{
		tx_done = 1;
		return HAL_ERROR;
	}

	/* CPU 在这里空等，真正搬数据的是 DMA */
	while(tx_done == 0U)
	{
	}

	return HAL_OK;
}

/*
 * @用 DMA 发送一个字符串
 */
HAL_StatusTypeDef UART_SendString(UART_HandleTypeDef *huart, const char *str)
{
	if(str == NULL)
	{
		return HAL_ERROR;
	}

	return UART_SendData(huart, (const uint8_t *)str, (uint16_t)strlen(str));
}

/*
 * @串口格式化打印
 * @说明: 先把整串格式化好，再一次性交给 DMA。
 *        buf 必须是 static：函数一返回局部数组就没了，而 DMA 还在发。
 */
int Serial_Printf(UART_HandleTypeDef *huart, const char *fmt, ...)
{
	static char buf[PRINTF_BUF_SIZE];
	va_list ap;
	int len;

	if((huart == NULL) || (fmt == NULL))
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

	if(UART_SendData(huart, (const uint8_t *)buf, (uint16_t)len) != HAL_OK)
	{
		return -1;
	}

	return len;
}

/*
 * @printf 重定向
 * @说明: 简单版——一个字符走一次 DMA。效率不高，但最容易看懂；
 *        等以后想看"攒够一行再发"的写法，再回来改这里。
 */
int fputc(int ch, FILE *f)
{
	uint8_t c = (uint8_t)ch;

	(void)f;

	if(huart_uart1 == NULL)
	{
		return ch;
	}

	UART_SendData(huart_uart1, &c, 1);

	return ch;
}
