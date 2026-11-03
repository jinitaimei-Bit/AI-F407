# -*- coding: utf-8 -*-
from pathlib import Path

p = Path("docs/USART串口通信图解教程.html")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    if old not in s:
        print("MISS:", old[:100])
        return
    s = s.replace(old, new, 1)


rep(
    "<p class=\"lead\">不要一上来就读“工程化”版本。把这段学习拆成 6 级台阶：每级只解决一个问题，同时只引入一个新麻烦。等你能说清“为什么下一级必须存在”，再回头看江科大的状态机，就不会懵了。</p>",
    "<p class=\"lead\">不要一上来就读“工程化”版本。把这段学习拆成 5 级台阶：每级只解决一个问题，同时只引入一个新麻烦。等你能说清“为什么下一级必须存在”，再回头看江科大的状态机，就不会懵了。</p>",
)

old_rungs = '''    <div class="ladder">
      <div class="rung"><div class="lvl">L0 · 4-1</div><div class="what"><b>阻塞收发 2 字节</b><span>先让串口通起来</span></div><div class="why">CPU 一直等；只能固定长度</div></div>
      <div class="rung"><div class="lvl">L1 · 4-2</div><div class="what"><b>中断收 2 字节</b><span>主循环自由</span></div><div class="why">每字节一次中断；回调要重新挂号</div></div>
      <div class="rung"><div class="lvl">L2 · 4-2-1</div><div class="what"><b>1 字节中断 + 行缓冲</b><span>能收不定长文本</span></div><div class="why">memcmp、NUL、函数名</div></div>
      <div class="rung"><div class="lvl">L3 · 4-3</div><div class="what"><b>DMA 收 2 字节</b><span>体会“硬件搬字节”</span></div><div class="why">2 字节用 DMA 不划算；buffer 仍会撞车</div></div>
      <div class="rung hot"><div class="lvl">L4 · 4-4</div><div class="what"><b>DMA + IDLE 收不定长</b><span>一帧多长都能截</span></div><div class="why">回调立刻重启会覆盖；main 还没消费</div></div>
      <div class="rung"><div class="lvl">L5 · 4-4-1</div><div class="what"><b>状态机 + 数据包</b><span>把字节流变成“帧”</span></div><div class="why">共享变量多；要画状态图才读得懂</div></div>
    </div>'''
new_rungs = '''    <div class="ladder">
      <div class="rung"><div class="lvl">L0 · 4-1</div><div class="what"><b>阻塞收发 2 字节</b><span>先让串口通起来</span></div><div class="why">CPU 一直等；只能固定长度</div></div>
      <div class="rung"><div class="lvl">L1 · 4-2</div><div class="what"><b>中断收 2 字节</b><span>主循环自由</span></div><div class="why">每字节一次中断；回调要重新挂号</div></div>
      <div class="rung"><div class="lvl">L2 · 4-2-1</div><div class="what"><b>1 字节中断 + 行缓冲</b><span>能收不定长文本</span></div><div class="why">memcmp、NUL、函数名</div></div>
      <div class="rung hot"><div class="lvl">L3 · 4-4</div><div class="what"><b>DMA + IDLE 收不定长</b><span>L2 的硬件搬运版</span></div><div class="why">回调立刻重启会覆盖；main 还没消费</div></div>
      <div class="rung"><div class="lvl">L4 · 4-4-1</div><div class="what"><b>状态机 + 数据包</b><span>把 L3 的 buffer 变成“帧”</span></div><div class="why">共享变量多；要画状态图才读得懂</div></div>
    </div>'''
rep(old_rungs, new_rungs)

rep(
    '<tr><td>4-3</td><td><code>main.c</code> + <code>bsp_uart.c</code></td><td>main 105 行；bsp 35–57 行</td><td>DMA 收发、同一个 buffer</td></tr>\n',
    "",
)
rep(
    '<tr><td>4-4</td><td><code>main.c</code> + <code>bsp_uart.c</code></td><td>main 95–96 行；bsp 7–15 行</td><td>IDLE 回调、重新装载、main 没消费</td></tr>',
    '<tr><td>4-4 · L3</td><td><code>main.c</code> + <code>bsp_uart.c</code></td><td>main 95–96 行；bsp 7–15 行</td><td>IDLE 回调、重新装载、main 没消费</td></tr>',
)

rep("<h3>六级台阶总表</h3>", "<h3>五级台阶总表</h3>")
rep(
    '<tr><td>L3 4-3</td><td><code>Receive_DMA</code></td><td>收满 2 字节</td><td>DMA</td><td>硬件搬运</td><td>2 字节不划算、共用 buffer</td></tr>\n',
    "",
)
rep(
    '<tr><td>L4 4-4</td><td><code>ReceiveToIdle_DMA</code></td><td>IDLE 或收满</td><td>DMA</td><td>不定长</td><td>重启覆盖、处理窗口</td></tr>',
    '<tr><td>L3 4-4</td><td><code>ReceiveToIdle_DMA</code></td><td>IDLE 或收满</td><td>DMA</td><td>不定长、硬件搬运</td><td>重启覆盖、buffer 所有权</td></tr>',
)
rep(
    '<tr><td>L5 4-4-1</td><td>状态机 + IT/DMA</td><td>包头/包尾/长度/CRC</td><td>均可</td><td>成帧、校验</td><td>状态/共享变量复杂</td></tr>',
    '<tr><td>L4 4-4-1</td><td>状态机 + L3 buffer</td><td>包头/包尾/长度/CRC</td><td>L3 DMA</td><td>成帧、校验</td><td>状态/共享变量复杂</td></tr>',
)

rep("L5-A：固定长度 HEX 包（1 字节中断）", "L4-A：固定长度 HEX 包（由 L3 的 buffer 喂入）")
rep("L5-A：main 消费数据包", "L4-A：main 消费数据包")
rep("L5-B：文本包状态机（@ ... CR LF）", "L4-B：文本包状态机（@ ... CR LF）")
rep("L5-B：文本命令解析", "L4-B：文本命令解析")

p.write_text(s, encoding="utf-8", newline="")
print("done, len", len(s))
