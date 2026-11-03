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


# L2 handshake flag in the L2/L3 comparison table.
rep(
    '<tr><td>main 怎么拿数据</td><td><code>ReadCmd()</code> + <code>rx_flag</code></td><td><code>rx_len</code> + <code>rx_flag</code>，取 <code>rx_data</code></td></tr>',
    '<tr><td>main 怎么拿数据</td><td><code>ReadCmd()</code> + <code>cmd_flag</code></td><td><code>rx_len</code> + <code>rx_flag</code>，取 <code>rx_data</code></td></tr>',
)

# Restart before processing in L3: the next DMA transfer can start while L4 parses the copy.
rep(
    '''            process_frame(frame, n);    /* 先不解析，交给 L4 */

            HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart1, rx_data,
                                         sizeof(rx_data));
            __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);''',
    '''            /* 先重启 DMA，再慢慢解析副本；下一帧不会等你 */
            HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart1, rx_data,
                                         sizeof(rx_data));
            __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);

            process_frame(frame, n);    /* 交给 L4 拆帧 */''',
)

# Remove duplicated L4 intro paragraph.
rep(
    '''    <p>注意：L4 不再新开 1 字节中断，也不重复写 DMA 启动；它只负责<strong>消费 L3 的 buffer</strong>。下一节会把这条“L3 收一整块 → L4 拆帧”的链路完整接起来。</p>


    <p>到这一级，问题已经不是“怎么收字节”，而是“<b>怎么知道这一堆字节里，哪几个属于同一帧</b>”。江科大的 4-4-1 用的是最经典的办法：<b>包头 + 固定长度数据 + 包尾 + 状态机</b>。下一节专门拆它。</p>''',
    '''    <p>注意：L4 不再新开 1 字节中断，也不重复写 DMA 启动；它只负责<strong>消费 L3 的 buffer</strong>。下一节会把这条“L3 收一整块 → L4 拆帧”的链路完整接起来。</p>''',
)

# Section 06 lead.
rep(
    '<p class="lead">你看到 4-4-1 懵，通常不是因为语法，而是因为它<strong>不是从上到下一行行执行的</strong>：一次中断只处理一个字节，靠几个 <code>static</code> 变量记住“收到哪一步”。把它画成状态图，代码就只是状态图的翻译。</p>',
    '<p class="lead">你看到 4-4-1 懵，通常不是因为语法，而是因为它<strong>不是从上到下一行行执行的</strong>：L3 先给你一整块 <code>frame</code>，L4 再用一个循环把每个字节喂给状态机；靠几个 <code>static</code> 变量记住“收到哪一步”。把它画成状态图，代码就只是状态图的翻译。</p>',
)

# Section 00 4-4-1 row.
rep(
    '<tr><td><b>4-4-1</b> 数据包</td><td>状态机 + 包头/包尾</td><td>中断或 DMA</td><td>把字节流变成“帧”</td><td>状态变量多、共享变量多，读起来容易懵</td></tr>',
    '<tr><td><b>4-4-1</b> 数据包</td><td>状态机 + 包头/包尾</td><td>L3 DMA + <code>Packet_Feed</code></td><td>把整块 buffer 变成“帧”</td><td>状态变量多、共享变量多，读起来容易懵</td></tr>',
)

p.write_text(s, encoding="utf-8", newline="")
print("done, len", len(s))
