# -*- coding: utf-8 -*-
from pathlib import Path

p = Path("docs/USART串口通信图解教程.html")
s = p.read_text(encoding="utf-8")

start_marker = "<h3>L3 · 4-3：把“逐字节搬”交给 DMA</h3>"
end_marker = "<h3>L5 · 4-4-1：数据包，把“字节流”变成“帧”</h3>"
start = s.index(start_marker)
end = s.index(end_marker)

new = r'''    <h3>L3 · 4-4：DMA + IDLE，把“中断不定长”升级成“硬件搬字节”</h3>
    <p>L2 已经能收一行：<code>rx_data</code> 收 1 字节，<code>rx_buffer</code> 累积，<code>\r\n</code> 结束。它的问题是<strong>每个字节都打断一次 CPU</strong>。L3 保留 L2 的“收完一帧再处理”思想，只把逐字节搬运交给 DMA。</p>

    <div class="callout tip">
      <span class="ct">这里删掉了“4-3 DMA 收 2 字节”</span>
      <p>2 个字节用 DMA 没有收益：配置、启动、中断的开销可能比 CPU 直接搬还大。真正值得学的是<strong>不定长 + IDLE</strong>，所以 L3 直接从 4-4 开始；它的对照物就是 L2 的中断不定长。</p>
    </div>

    <h4>先对比：L2 和 L3 到底换了什么</h4>
    <div class="table-wrap">
      <table class="compact">
        <thead><tr><th>维度</th><th>L2 · 中断不定长（4-2-1）</th><th>L3 · DMA 不定长（4-4）</th></tr></thead>
        <tbody>
          <tr><td>当前数据放哪</td><td><code>rx_data</code>（1 字节）</td><td><code>rx_data[64]</code>（DMA 直接写）</td></tr>
          <tr><td>谁来搬</td><td>CPU，在 RXNE 中断里</td><td>DMA，硬件搬</td></tr>
          <tr><td>一帧怎么结束</td><td><code>\r\n</code> 或长度判断</td><td>IDLE（线路空闲）或收满 64 字节</td></tr>
          <tr><td>CPU 打断</td><td>每字节 1 次</td><td>每帧 1 次（<code>RxEventCallback</code>）</td></tr>
          <tr><td>main 怎么拿数据</td><td><code>ReadCmd()</code> + <code>rx_flag</code></td><td><code>rx_len</code> + <code>rx_flag</code>，取 <code>rx_data</code></td></tr>
          <tr><td>新问题</td><td>ISR 太频繁</td><td>buffer 所有权、重新装载 DMA</td></tr>
        </tbody>
      </table>
    </div>

    <p>L3 的启动和回调可以写得很短：</p>
    <div class="code-card">
      <div class="code-head"><span class="dots"><i></i><i></i><i></i></span><span class="name">L3：DMA + IDLE 的最小骨架</span><button class="copy-btn" type="button">复制</button></div>
      <pre><code>static uint8_t rx_data[64];          /* DMA 目标缓冲区 */
volatile uint16_t rx_len;           /* 本帧实际长度 */
volatile uint8_t  rx_flag;          /* 一帧收完 */

/* main.c：启动 DMA + IDLE */
HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart1, rx_data, sizeof(rx_data));
__HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);

/* bsp_uart.c：IDLE / 收满时回调 */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart,
                                uint16_t Size)
{
    if (huart-&gt;Instance == USART1)
    {
        rx_len = Size;              /* Size 是本帧实际字节数 */
        rx_flag = 1;                /* 告诉 main：可以取数据了 */
        /* 先不重启，等 main 取走；或者立刻重启但改用双缓冲 */
    }
}</code></pre>
    </div>

    <p>三个关键点：</p>
    <div class="grid grid-3">
      <div class="card teal"><h4><code>Size</code> 是什么</h4><p>这一帧实际收到的字节数，不是缓冲区大小。收到 5 字节就是 5，收到 64 字节就是 64。</p></div>
      <div class="card blue"><h4>为什么关 HT</h4><p>DMA 默认在半缓冲区也中断。关掉 <code>DMA_IT_HT</code>，只在 IDLE 或收满时回调一次，逻辑简单。</p></div>
      <div class="card orange"><h4>为什么还要重启</h4><p>Normal 模式下，一次 IDLE/收满后 DMA 停了。不重新调用 <code>ReceiveToIdle_DMA</code>，下一帧不会来。</p></div>
    </div>

    <div class="callout warn">
      <span class="ct">L3 的真正问题：main 还没读，回调已经重启了</span>
      <p>如果回调里保存 <code>Size</code> 后立刻重新装载 DMA，下一帧在 main 读取 <code>rx_data</code> 之前到达，新数据会直接覆盖旧数据。<code>rx_len</code> 只是长度，不是数据的副本。正确做法二选一：<b>回调只置标志，main 处理完再重启</b>（会丢处理期间的数据）；或<b>双缓冲/环形缓冲</b>（回调快速切到另一块，main 慢慢处理）。</p>
    </div>

    <p>把“先处理再重启”写成代码，仍然沿用 L2 的 <code>rx_len</code> / <code>rx_flag</code>：</p>
    <div class="code-card">
      <div class="code-head"><span class="dots"><i></i><i></i><i></i></span><span class="name">L3 改进：回调只记录，main 复制后重启</span><button class="copy-btn" type="button">复制</button></div>
      <pre><code>static uint8_t  rx_data[64];        /* DMA 直接写这里 */
static uint8_t  frame[64];          /* main 的副本 */
volatile uint16_t rx_len;
volatile uint8_t  rx_flag;

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart,
                                uint16_t Size)
{
    if (huart-&gt;Instance == USART1)
    {
        rx_len = Size;
        rx_flag = 1;
        /* 这里先不重启：等 main 把数据取走 */
    }
}

int main(void)
{
    /* ... 初始化 ... */
    HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart1, rx_data, sizeof(rx_data));
    __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);

    while (1)
    {
        if (rx_flag)
        {
            __disable_irq();
            uint16_t n = rx_len;
            memcpy(frame, rx_data, n);
            rx_flag = 0;
            __enable_irq();

            process_frame(frame, n);    /* 先不解析，交给 L4 */

            HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart1, rx_data,
                                         sizeof(rx_data));
            __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);
        }
    }
}</code></pre>
    </div>
    <p class="code-note"><b>这级的产出：</b>不是“收到一个字节”，而是<strong>一整块 <code>frame</code> + 长度 <code>n</code></strong>。L4 的数据包层就从这个 buffer 开始，不再自己收字节。<b>这级的问题：</b>处理期间如果对方继续发，数据会丢；要真正连续收，需要双缓冲/环形缓冲，或者提高处理速度。</p>

    <h3>L4 · 4-4-1：数据包，把 L3 的 buffer 变成“帧”</h3>
    <p>到这一级，问题已经不是“怎么收字节”，而是“<b>怎么知道 L3 给的这一块 <code>frame</code> 里，哪几个字节属于同一帧</b>”。江科大 4-4-1 用的是最经典的办法：<b>包头 + 固定长度数据 + 包尾 + 状态机</b>。</p>
    <p>注意：L4 不再新开 1 字节中断，也不重复写 DMA 启动；它只负责<strong>消费 L3 的 buffer</strong>。下一节会把这条“L3 收一整块 → L4 拆帧”的链路完整接起来。</p>

'''

s = s[:start] + new + s[end + len("<h3>L5 · 4-4-1：数据包，把“字节流”变成“帧”</h3>"):]
p.write_text(s, encoding="utf-8", newline="")
print("replaced ladder block, len", len(s))
