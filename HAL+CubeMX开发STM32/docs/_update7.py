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


# Hero / stats
rep(
    '<p class="sub">用你仓库里的 <b>4-1 / 4-2 / 4-2-1 / 4-3 / 4-4</b> 代码，讲透串口的<b>帧、轮询、中断、DMA、数据包</b>。每一节都先给图，再给结论，最后落到你能改的那几行代码。</p>',
    '<p class="sub">用你仓库里的 <b>4-1 / 4-2 / 4-2-1 / 4-4</b> 代码，讲透串口的<b>帧、轮询、中断、DMA、数据包</b>。每一节都先给图，再给结论，最后落到你能改的那几行代码。</p>',
)
rep('<div class="stat"><span class="k">代码阶梯</span><span class="v">L0 → L5</span></div>',
    '<div class="stat"><span class="k">代码阶梯</span><span class="v">L0 → L4</span></div>')

# Section 00 table
rep(
    '<tr><td><b>4-3</b> DMA + USART</td><td><code>HAL_UART_Receive_DMA</code></td><td>DMA 搬，CPU 收完成中断</td><td>体会 DMA 的“不用逐字节打扰”</td><td>只收固定 2 字节；2 字节用 DMA 其实不划算</td></tr>\n',
    "",
)
rep(
    "<h3>你仓库里的 5 个工程 + 数据包一节，正好是一条学习路径</h3>",
    "<h3>你仓库里的 4 个工程 + 数据包一节，正好是一条学习路径</h3>",
)

# Section 03 heading
rep(
    "<h3>为什么 4-3 已经用了 DMA，还开着 <code>USART1_IRQn</code>？</h3>",
    "<h3>为什么 4-4 已经用了 DMA，还开着 <code>USART1_IRQn</code>？</h3>",
)

# Section 06 cards
rep(
    '<p>主函数没有 <code>while</code> 在等一帧。每来一个字节，中断跑一次，处理完就返回。你看到的 <code>if/else</code> 是“这一字节该怎么处理”，不是“整帧的流程”。</p>',
    '<p>L3 的回调先给你一整块 <code>frame</code>，L4 再用一个循环把每个字节喂给 <code>Packet_Feed()</code>。你看到的 <code>if/else</code> 是“这一字节该怎么处理”，不是“整帧的流程”。</p>',
)
rep(
    '<p><code>RxState</code> 记住阶段，<code>pRxPacket</code> 记住位置。它们跨中断存活，所以代码读起来“跳来跳去”。画一张状态图，就能把“跳”变成“箭头”。</p>',
    '<p><code>RxState</code> 记住阶段，<code>pRxPacket</code> 记住位置。它们跨字节、跨调用存活，所以代码读起来“跳来跳去”。画一张状态图，就能把“跳”变成“箭头”。</p>',
)
rep(
    '<h3>ISR 和 main 靠全局变量握手</h3>\n        <p><code>Serial_RxFlag</code> 是“帧好了”的信号：ISR 置 1，main 查 1，处理完清 0。它不是普通变量，而是<strong>并发接口</strong>；所以要注意 <code>volatile</code>、原子性和覆盖。</p>',
    '<h3>两层握手不要混</h3>\n        <p>L3 的 <code>rx_flag</code> 是“DMA 收到一整块”；L4 的 <code>g_packet_ready</code> / <code>text_flag</code> 是“数据包/一行解析好了”。前者由 DMA 回调置位，后者由 <code>Packet_Feed()</code> 置位，main 分别消费。</p>',
)

# Section 06 table and wording
rep(
    '<tr><td><code>USART1_IRQHandler</code></td><td>每字节中断入口</td><td><code>HAL_UART_RxCpltCallback</code></td><td>HAL 已经帮你读 DR 了吗？</td></tr>',
    '<tr><td><code>USART1_IRQHandler</code></td><td>L1/L2 的每字节中断入口</td><td><code>HAL_UART_RxCpltCallback</code></td><td>HAL 已经帮你读 DR 了吗？</td></tr>\n          <tr><td>L3 的 <code>RxEventCallback</code></td><td>一整块 buffer + <code>Size</code></td><td><code>Packet_Feed(frame[i])</code></td><td>数据包层还需要自己收字节吗？</td></tr>',
)
rep(
    '/* 伪代码：每次中断喂一个字节 */',
    '/* 伪代码：每次喂一个字节（byte 来自 L3 的 frame[i]） */',
)
rep(
    '<p>假设串口依次收到：<code>00 FF 01 02 03 04 FE</code>。把每个字节、状态、动作列成表，你会发现它其实很“笨”，一次只做一件事。</p>',
    '<p>假设 L3 的 <code>frame</code> 是 <code>00 FF 01 02 03 04 FE</code>。L4 依次把它喂给状态机；把每个字节、状态、动作列成表，你会发现它其实很“笨”，一次只做一件事。</p>',
)
rep(
    '    <p>main 里的解析就非常“人类”了：</p>    <div class="code-card">',
    '    <p>main 里的解析就非常“人类”了：</p>\n    <div class="code-card">',
)

# Section 09 card
rep(
    '<h4>4-3 / 4-4：buffer 所有权</h4>\n        <p>4-3 的 TX/RX 共用 <code>rx_data</code>；4-4 回调立刻重启 DMA，main 还没读就可能被覆盖。先明确“这块 buffer 现在归谁”，再谈性能。</p>',
    '<h4>4-4：buffer 所有权</h4>\n        <p>L3 的 <code>rx_data</code> 是 DMA 正在写的缓冲区；main 复制到 <code>frame</code> 之后才能安全解析。回调立刻重启 DMA 时，如果 main 还没读，<code>rx_data</code> 就可能被下一帧覆盖。先明确“这块 buffer 现在归谁”，再谈性能。</p>',
)

# Remove fixed-length DMA quick-reference row.
rep(
    '<tr><td>DMA 收固定长度</td><td><code>HAL_UART_Receive_DMA</code></td><td><code>HAL_UART_RxCpltCallback</code></td><td>Normal 模式要重启</td></tr>\n',
    "",
)

# Footer: remove 4-3 link and PDF note.
rep(
    '      <a href="../4-3%20DMA%2BUSART%E4%B8%B2%E5%8F%A3%E6%8E%A7%E5%88%B6LED/main/Hardware/bsp_uart.c">4-3 bsp_uart.c</a>\n',
    "",
)
rep(
    '<p class="small">学习笔记 · 生成于 2026-10-27 · 如果图片/代码在 PDF 里被分页切断，以 HTML 版为准。</p>',
    '<p class="small">学习笔记 · 生成于 2026-10-27 · 本文按你的 4-1 / 4-2 / 4-2-1 / 4-4 代码整理。</p>',
)

# Remove the explicit 4-3 mention in the new callout.
rep(
    '<span class="ct">这里删掉了“4-3 DMA 收 2 字节”</span>',
    '<span class="ct">这里不再保留 2 字节 DMA 过渡</span>',
)

p.write_text(s, encoding="utf-8", newline="")
print("done, len", len(s))
