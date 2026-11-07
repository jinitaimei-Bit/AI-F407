# 4-5 环形缓冲队列（第一版）

这一课不重写 4-4，只加一个“字节暂存柜”：DMA 回调把收到的字节塞进环形队列，main 按自己的速度取。这样“收”和“处理”就不再绑在同一时刻。

## 文件

| 文件 | 作用 |
| --- | --- |
| `ring_buffer.h` | 队列结构体和 API |
| `ring_buffer.c` | 单生产者/单消费者的无锁实现 |

容量由 `RING_BUFFER_SIZE` 决定，默认 256，必须是 2 的幂；实际最多存 255 字节，留一个空位区分“满”和“空”。

## 怎么加进 Keil 工程

1. 把 `ring_buffer.c` 加入 Keil 的 `Hardware` 分组；
2. 把 `4-5 环形缓冲队列` 目录加进 `Include Paths`；
3. 在 `bsp_uart.c` 或 `main.c` 里 `#include "ring_buffer.h"`。

## 最小接入：只改 4-4 的三个位置

### 1）定义队列并初始化

```c
#include "ring_buffer.h"

static RingBuffer_t g_rx_ring;

void UART_Init(UART_HandleTypeDef *huart)
{
    huart_uart1 = huart;
    RingBuffer_Init(&g_rx_ring);
    HAL_UARTEx_ReceiveToIdle_DMA(huart_uart1, dma_rx_buf, RX_BUF_SIZE);
}
```

### 2）DMA 回调里“只入队”，不解析

```c
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
    uint16_t i;

    /* 半缓冲区事件不是一帧，忽略 */
    if (HAL_UARTEx_GetRxEventType(huart) == HAL_UART_RXEVENT_HT)
    {
        return;
    }

    /* 先把这一帧的原始字节全部塞进队列 */
    for (i = 0; i < Size; i++)
    {
        (void)RingBuffer_PutByte(&g_rx_ring, dma_rx_buf[i]);
    }

    /* 立刻重启 DMA，继续收下一帧 */
    HAL_UARTEx_ReceiveToIdle_DMA(huart, dma_rx_buf, RX_BUF_SIZE);
}
```

`RingBuffer_PutByte()` 返回 0 表示队列满。第一版先“丢新字节”，并在调试时统计丢包次数；不要悄悄覆盖还没读的数据。

### 3）main 里按自己的节奏取

```c
uint8_t rx_data;

while (1)
{
    while (RingBuffer_GetByte(&g_rx_ring, &rx_data) != 0U)
    {
        Parser_Feed(rx_data);       /* 逐字节喂给命令/数据包状态机 */
    }

    /* 这里可以放 LED、按键、显示等其它任务 */
}
```

## 为什么这样能解耦

```text
DMA 回调：收 20 字节 -> 全部入队 -> 立刻回去收下一帧
main    ：有空才从队列取 1 字节 -> 解析
```

- 回调不再等 main；
- main 不再决定“什么时候重启 DMA”；
- 队列短时间能吸收突发数据；
- 但队列也会满，所以必须定义“满了怎么办”。

## 四个必须注意的点

1. **单生产者/单消费者**：只有 DMA 回调写 `head`，只有 main 写 `tail`。多一个生产者/消费者就要加临界区。
2. **容量是 2 的幂**：用 `& (SIZE-1)` 代替 `%`，所以不能改成 100、200 这种数。
3. **满时不要覆盖未读数据**：本实现返回 0，由调用者决定丢新数据还是报错。
4. **`volatile` 只保证“每次都真的读写”**：它不保证多字节结构体原子；本实现靠“一个指针只由一方写”避开锁。

## 建议的练习顺序

1. 先只加队列，不动 4-4 的解析代码；用调试器看 `head/tail` 是否在动。
2. 把回调里的 `memcpy(frame_buf, ...)` 改成“逐字节入队”，main 先只打印取出的字节。
3. 确认不丢数据后，再把 `Parser_Feed()` 接到 L4 的 `Packet_Feed()` / `Text_Feed()`。
4. 最后加“队列满/溢出计数”，并用连续 1000 帧测试。

> 这一版故意不把 TX 也做成环形队列。先把 RX 的“生产者/消费者”想清楚，下一步再加 `tx_data` 发送队列，难度会低很多。
