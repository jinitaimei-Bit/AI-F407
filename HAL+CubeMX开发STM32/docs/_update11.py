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


rep(
    '<span class="ct">L3 的真正问题：main 还没读，回调已经重启了</span>\n      <p>如果回调里保存 <code>Size</code> 后立刻重新装载 DMA，下一帧在 main 读取 <code>rx_data</code> 之前到达，新数据会直接覆盖旧数据。<code>rx_len</code> 只是长度，不是数据的副本。正确做法二选一：<b>回调只置标志，main 处理完再重启</b>（会丢处理期间的数据）；或<b>双缓冲/环形缓冲</b>（回调快速切到另一块，main 慢慢处理）。</p>',
    '<span class="ct">L3 的真正问题：重启后，rx_data 可能被下一帧覆盖</span>\n      <p>如果回调里保存 <code>Size</code> 后立刻重新装载 DMA，下一帧在 main 读取 <code>rx_data</code> 之前到达，新数据会直接覆盖旧数据。<code>rx_len</code> 只是长度，不是数据的副本。正确做法二选一：<b>回调只置标志，main 先复制到 <code>frame</code>、立刻重启 DMA，再解析副本</b>；或<b>双缓冲/环形缓冲</b>（回调快速切到另一块，main 慢慢处理）。</p>',
)
rep(
    '<p>把“先处理再重启”写成代码，仍然沿用 L2 的 <code>rx_len</code> / <code>rx_flag</code>：</p>',
    '<p>把“先复制、再重启、后解析”写成代码，仍然沿用 L2 的 <code>rx_len</code> / <code>rx_flag</code>：</p>',
)
rep(
    '<p class="code-note"><b>这级的产出：</b>不是“收到一个字节”，而是<strong>一整块 <code>frame</code> + 长度 <code>n</code></strong>。L4 的数据包层就从这个 buffer 开始，不再自己收字节。<b>这级的问题：</b>处理期间如果对方继续发，数据会丢；要真正连续收，需要双缓冲/环形缓冲，或者提高处理速度。</p>',
    '<p class="code-note"><b>这级的产出：</b>不是“收到一个字节”，而是<strong>一整块 <code>frame</code> + 长度 <code>n</code></strong>。L4 的数据包层就从这个 buffer 开始，不再自己收字节。<b>这级的问题：</b>如果两帧都在 main 取走前到达，<code>rx_data</code> 会被后一帧覆盖；要真正连续收，需要双缓冲/环形缓冲。</p>',
)
rep(
    '<h3>逐字节走一遍，别再“脑内并行”</h3>\n    <p>假设 L3 的 <code>frame</code> 是 <code>00 FF 01 02 03 04 FE</code>。L4 依次把它喂给状态机；把每个字节、状态、动作列成表，你会发现它其实很“笨”，一次只做一件事。</p>',
    '<h3>逐字节走一遍，别再“脑内并行”</h3>\n    <p>假设 L3 的 <code>frame</code> 是 <code>00 FF 01 02 03 04 FE</code>。L4 依次把它喂给状态机；把每个字节、状态、动作列成表，你会发现它其实很“笨”，一次只做一件事。</p>',
)
# Table header: input is fed, not received live.
rep(
    '<thead><tr><th>序号</th><th>收到</th><th>进入前状态</th><th>动作</th><th>离开后状态</th><th>payload</th><th>ready</th></tr></thead>',
    '<thead><tr><th>序号</th><th>喂入</th><th>进入前状态</th><th>动作</th><th>离开后状态</th><th>payload</th><th>cmd_flag</th></tr></thead>',
)
# Bridge code: make it clear the function is defined below.
rep(
    '''for (uint16_t i = 0; i &lt; n; i++)
{
    Packet_Feed(frame[i]);      /* 每个字节喂给数据包状态机 */
}''',
    '''/* Packet_Feed 的定义见下面 L4-A */
for (uint16_t i = 0; i &lt; n; i++)
{
    Packet_Feed(frame[i]);      /* 每个字节喂给数据包状态机 */
}''',
)
# Indentation of L3 row in the summary table.
rep(
    '                    <tr><td>L3 4-4</td>',
    '          <tr><td>L3 4-4</td>',
)

p.write_text(s, encoding="utf-8", newline="")
print("done, len", len(s))
