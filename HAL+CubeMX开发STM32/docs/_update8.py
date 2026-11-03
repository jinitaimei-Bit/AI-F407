# -*- coding: utf-8 -*-
from pathlib import Path

p = Path("docs/USART串口通信图解教程.html")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    if old not in s:
        print("MISS:", old[:120])
        return
    s = s.replace(old, new, 1)


# L2 uses cmd_flag (command/line ready), like 4-2.
start = s.index("<h3>L2 · 4-2-1：一字节中断 + rx_buffer 行缓冲</h3>")
end = s.index("<h3>L3 · 4-4：DMA + IDLE")
block = s[start:end].replace("rx_flag", "cmd_flag")
s = s[:start] + block + s[end:]

# Text packet also uses cmd_flag for "one command line ready".
s = s.replace("text_flag", "cmd_flag")

# 00 naming convention
rep(
    '<p>接收变量一律用 <code>rx_data</code>：4-1 / 4-2 是 <code>rx_data[2]</code>，4-1-1 / 4-2-1 是单字节 <code>rx_data</code>；命令副本是 <code>cmd</code> + <code>cmd_flag</code>，整行缓存是 <code>rx_buffer</code> + <code>rx_len</code> + <code>rx_flag</code>。旧的接收变量名不再使用。</p>',
    '<p>接收统一叫 <code>rx_data</code>，发送统一叫 <code>tx_data</code>；命令/一行就绪用 <code>cmd_flag</code>；整行缓存是 <code>rx_buffer</code> + <code>rx_len</code>；L3 底层 DMA 块就绪用 <code>rx_flag</code>，与命令层的 <code>cmd_flag</code> 分开。旧的接收/发送变量名不再使用。</p>',
)

# L0: separate tx_data from rx_data.
rep(
    '''// char message[] = "Hello world";
static uint8_t rx_data[2];

while (1)
{
    HAL_UART_Transmit(&amp;huart1, rx_data, 2, HAL_MAX_DELAY);
    HAL_UART_Receive(&amp;huart1, rx_data, 2, HAL_MAX_DELAY);

    /* 下面是一堆被注释掉的 LED 解析代码 */
}''',
    '''// char tx_data[] = "Hello world";
static uint8_t tx_data[2];
static uint8_t rx_data[2];

while (1)
{
    HAL_UART_Transmit(&amp;huart1, tx_data, 2, HAL_MAX_DELAY);
    HAL_UART_Receive(&amp;huart1, rx_data, 2, HAL_MAX_DELAY);

    /* 下面是一堆被注释掉的 LED 解析代码 */
}''',
)
rep(
    '''    const char *hello = "USART ready\\r\\n";
    HAL_UART_Transmit(&amp;huart1, (uint8_t *)hello,
                      (uint16_t)strlen(hello), 100);''',
    '''    const char *tx_data = "USART ready\\r\\n";
    HAL_UART_Transmit(&amp;huart1, (uint8_t *)tx_data,
                      (uint16_t)strlen(tx_data), 100);''',
)

# 02 local TX buffer example.
rep(
    '<p>在函数里定义局部数组 <code>char tx[100]</code>，调用 <code>HAL_UART_Transmit_IT(huart, tx, len)</code> 后函数返回。中断/DMA 之后才去读 <code>tx</code>，但栈上的内容已经失效——发出去是垃圾。你现在的 <code>4-2-1</code> 不发送，但 <code>ReadCmd()</code> 里的 <code>memcmp</code> 也是同一类问题：<b>看起来在复制，实际只是比较</b>。</p>',
    '<p>在函数里定义局部数组 <code>char tx_data[100]</code>，调用 <code>HAL_UART_Transmit_IT(huart, tx_data, len)</code> 后函数返回。中断/DMA 之后才去读 <code>tx_data</code>，但栈上的内容已经失效——发出去是垃圾。你现在的 <code>4-2-1</code> 不发送，但 <code>ReadCmd()</code> 里的 <code>memcmp</code> 也是同一类问题：<b>看起来在复制，实际只是比较</b>。</p>',
)

# 07 send examples.
rep(
    '''/* 1) 发文本：字符串的每个字符按 ASCII 编码 */
const char *s = "123";
HAL_UART_Transmit(&amp;huart1, (uint8_t *)s, 3, 100);
/* 线上：31 32 33 */

/* 2) 发一个字节 0x7B（十进制 123） */
uint8_t b = 123;
HAL_UART_Transmit(&amp;huart1, &amp;b, 1, 100);
/* 线上：7B */''',
    '''/* 1) 发文本：字符串的每个字符按 ASCII 编码 */
const char *tx_text = "123";
HAL_UART_Transmit(&amp;huart1, (uint8_t *)tx_text, 3, 100);
/* 线上：31 32 33 */

/* 2) 发一个字节 0x7B（十进制 123） */
uint8_t tx_data = 123;
HAL_UART_Transmit(&amp;huart1, &amp;tx_data, 1, 100);
/* 线上：7B */''',
)

# XOR frame -> tx_data.
rep(
    '''/* 发送：先组包 */
uint8_t frame[8] = {0xFF, p[0], p[1], p[2], p[3], 0, 0xFE};
frame[5] = xor_checksum(&amp;frame[1], 4);
HAL_UART_Transmit(&amp;huart1, frame, sizeof(frame), 100);''',
    '''/* 发送：先组包 */
uint8_t tx_data[8] = {0xFF, p[0], p[1], p[2], p[3], 0, 0xFE};
tx_data[5] = xor_checksum(&amp;tx_data[1], 4);
HAL_UART_Transmit(&amp;huart1, tx_data, sizeof(tx_data), 100);''',
)

# fputc local byte -> tx_data.
rep(
    '''    uint8_t c = (uint8_t)ch;
    HAL_UART_Transmit(&amp;huart1, &amp;c, 1, HAL_MAX_DELAY);''',
    '''    uint8_t tx_data = (uint8_t)ch;
    HAL_UART_Transmit(&amp;huart1, &amp;tx_data, 1, HAL_MAX_DELAY);''',
)

# 08 DMA+IDLE example: rx_dma -> rx_data; local -> rx_buffer; rx_ready -> rx_flag.
rep(
    '''static uint8_t rx_dma[RX_DMA_SIZE];
volatile uint16_t rx_len;
volatile uint8_t  rx_ready;''',
    '''static uint8_t rx_data[RX_DMA_SIZE];
volatile uint16_t rx_len;
volatile uint8_t  rx_flag;''',
)
rep(
    'HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart2, rx_dma, sizeof(rx_dma));',
    'HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart2, rx_data, sizeof(rx_data));',
)
rep(
    '        rx_ready = 1;',
    '        rx_flag = 1;',
)
rep(
    '''    if (!rx_ready) return;

    __disable_irq();
    uint16_t n = rx_len;
    uint8_t local[RX_DMA_SIZE];
    memcpy(local, rx_dma, n);
    rx_ready = 0;
    __enable_irq();

    /* 这里解析 local[0..n-1]：GPS 找 $，ESP 找 OK/ERROR */
    ParseModuleData(local, n);

    HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart2, rx_dma, sizeof(rx_dma));''',
    '''    if (!rx_flag) return;

    __disable_irq();
    uint16_t n = rx_len;
    uint8_t rx_buffer[RX_DMA_SIZE];
    memcpy(rx_buffer, rx_data, n);
    rx_flag = 0;
    __enable_irq();

    /* 这里解析 rx_buffer[0..n-1]：GPS 找 $，ESP 找 OK/ERROR */
    ParseModuleData(rx_buffer, n);

    HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart2, rx_data, sizeof(rx_data));''',
)

p.write_text(s, encoding="utf-8", newline="")
print("done, len", len(s))
