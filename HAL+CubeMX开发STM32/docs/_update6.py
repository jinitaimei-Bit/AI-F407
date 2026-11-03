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


# 1) Bridge: L4 only consumes L3's buffer.
old_heading = "<h3>先做最简单的：固定 4 字节 HEX 包</h3>"
bridge = r'''    <h3>先接上 L3：数据包层只消费 buffer</h3>
    <p>L3 已经给了你一整块 <code>frame</code> 和长度 <code>n</code>。L4 不要重新开 1 字节中断，也不重复写 DMA 启动；它只做一件事：<b>把 <code>frame[0..n-1]</code> 逐个喂给状态机</b>。</p>
    <div class="code-card">
      <div class="code-head"><span class="dots"><i></i><i></i><i></i></span><span class="name">L3 → L4 的衔接：一行循环就够了</span><button class="copy-btn" type="button">复制</button></div>
      <pre><code>/* 这段放在 L3 的 main 循环里：已经复制到 frame、已经重启 DMA */
for (uint16_t i = 0; i &lt; n; i++)
{
    Packet_Feed(frame[i]);      /* 每个字节喂给数据包状态机 */
}

if (g_packet_ready)             /* Packet_Feed 收满一帧后置 1 */
{
    /* 处理 g_packet[0..3] */
    g_packet_ready = 0;
}</code></pre>
    </div>

    <h3>先做最简单的：固定 4 字节 HEX 包</h3>'''
rep(old_heading, bridge)

# 2) Replace L4-A code block: Packet_Feed instead of a 1-byte ISR.
start = s.index("<p>把它翻译成 HAL 的 1 字节中断代码，就是下面这样。")
end = s.index("<p>main 只负责“消费”完整帧，不参与逐字节状态：")
new_code = r'''    <p>先把状态机写成一个普通函数 <code>Packet_Feed()</code>。它不关心字节是中断来的、DMA 来的，还是循环里喂的；只负责“当前状态 + 新字节 → 下一状态”。</p>
    <div class="code-card">
      <div class="code-head"><span class="dots"><i></i><i></i><i></i></span><span class="name">L4-A：Packet_Feed（由 L3 的 frame 喂入）</span><button class="copy-btn" type="button">复制</button></div>
      <pre><code>#include &lt;string.h&gt;

typedef enum {
    RX_WAIT_HEAD = 0,
    RX_RECV_DATA,
    RX_WAIT_TAIL
} rx_state_t;

static rx_state_t s_state = RX_WAIT_HEAD;
static uint8_t    s_payload[4];
static uint8_t    s_index;

uint8_t          g_packet[4];
volatile uint8_t g_packet_ready;

static void Packet_Feed(uint8_t byte)
{
    switch (s_state)
    {
    case RX_WAIT_HEAD:
        if (byte == 0xFF) {
            s_state = RX_RECV_DATA;
            s_index = 0;
        }
        break;

    case RX_RECV_DATA:
        s_payload[s_index++] = byte;
        if (s_index &gt;= 4)
            s_state = RX_WAIT_TAIL;
        break;

    case RX_WAIT_TAIL:
        if (byte == 0xFE) {
            memcpy(g_packet, s_payload, 4);
            g_packet_ready = 1;       /* 告诉 main：有一帧了 */
        }
        /* 不管包尾对不对，都回到找包头 */
        s_state = RX_WAIT_HEAD;
        break;
    }
}</code></pre>
    </div>
    <p class="code-note">注意：这里没有 <code>HAL_UART_Receive_IT</code>，也没有“重新挂号”。接收节奏由 L3 的 DMA+IDLE 控制；<code>Packet_Feed()</code> 只负责拆帧。</p>

'''
s = s[:start] + new_code + s[end:]

# 3) Replace main consumer block.
start = s.index("<p>main 只负责“消费”完整帧，不参与逐字节状态：")
end = s.index('<h3>逐字节走一遍，别再“脑内并行”</h3>')
new_main = r'''    <p>main 只负责“消费”完整帧，不参与逐字节状态。把 L3 的取数据、重启 DMA 和 L4 的喂字节串起来：</p>
    <div class="code-card">
      <div class="code-head"><span class="dots"><i></i><i></i><i></i></span><span class="name">L4-A：L3 收到一块 → L4 拆出一帧</span><button class="copy-btn" type="button">复制</button></div>
      <pre><code>if (rx_flag)                         /* L3：DMA+IDLE 收到一块 */
{
    __disable_irq();
    uint16_t n = rx_len;
    memcpy(frame, rx_data, n);
    rx_flag = 0;
    __enable_irq();

    /* 先重启 DMA，保证下一帧能进来 */
    HAL_UARTEx_ReceiveToIdle_DMA(&amp;huart1, rx_data, sizeof(rx_data));
    __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT);

    /* 再把这一块逐字节喂给 L4 */
    for (uint16_t i = 0; i &lt; n; i++)
        Packet_Feed(frame[i]);

    if (g_packet_ready)
    {
        uint8_t p[4];

        __disable_irq();
        memcpy(p, g_packet, 4);
        g_packet_ready = 0;
        __enable_irq();

        /* 这里才是业务：p[0] 选 LED，p[1] 选开关... */
        if (p[0] == 0x01) LED1_ON();
        if (p[0] == 0x00) LED1_OFF();
    }
}</code></pre>
    </div>

'''
s = s[:start] + new_main + s[end:]

# 4) Replace text packet section with Text_Feed (same L3 input).
start = s.index('<h3>从 HEX 包到文本包：把“数据”换成 ASCII</h3>')
end = s.index('<p>main 里的解析就非常“人类”了：</p>')
new_text = r'''    <h3>从 HEX 包到文本包：同一套 L3 输入</h3>
    <p>文本包也不新开中断：L3 的 <code>frame</code> 循环里，把 <code>Packet_Feed</code> 换成 <code>Text_Feed</code> 即可。包头是 <code>@</code>，正文是 ASCII，包尾是 <code>\r\n</code>。这里用 <code>text_flag</code> 表示“一行到了”，避免和 L3 的 <code>rx_flag</code> 重名。</p>
    <div class="code-card">
      <div class="code-head"><span class="dots"><i></i><i></i><i></i></span><span class="name">L4-B：Text_Feed（由 L3 的 frame 喂入）</span><button class="copy-btn" type="button">复制</button></div>
      <pre><code>#define RX_LINE_MAX 64

typedef enum {
    TXT_WAIT_AT = 0,
    TXT_BODY,
    TXT_WAIT_LF
} txt_state_t;

static txt_state_t s_txt_state = TXT_WAIT_AT;
static char        rx_buffer[RX_LINE_MAX];
static uint16_t    rx_len;
static volatile uint8_t text_flag;

static void Text_Feed(uint8_t byte)
{
    switch (s_txt_state)
    {
    case TXT_WAIT_AT:
        /* 上一行还没被 main 取走时，先不接新包 */
        if (byte == '@' &amp;&amp; !text_flag) {
            s_txt_state = TXT_BODY;
            rx_len = 0;
        }
        break;

    case TXT_BODY:
        if (byte == '\r') {
            s_txt_state = TXT_WAIT_LF;
        } else if (rx_len &lt; RX_LINE_MAX - 1) {
            rx_buffer[rx_len++] = (char)byte;
        } else {
            s_txt_state = TXT_WAIT_AT;   /* 太长：丢弃，重新找头 */
        }
        break;

    case TXT_WAIT_LF:
        if (byte == '\n') {
            rx_buffer[rx_len] = '\0';   /* 给 strcmp/printf 用 */
            text_flag = 1;
        }
        /* 不管是 \n 还是别的，都重新找下一个 @ */
        s_txt_state = TXT_WAIT_AT;
        break;
    }
}</code></pre>
    </div>
    <p>注意 <code>TXT_WAIT_AT</code> 里的 <code>!text_flag</code>：上一帧还没被 main 取走时，不要开始新帧，否则会覆盖。这个“谁先谁后”的细节，就是工程代码和 demo 的分界线。</p>
    <p>main 里的解析就非常“人类”了：</p>'''
s = s[:start] + new_text + s[end:]

# 5) Replace text main parse block (until the text-packet warning callout).
start = s.index('<p>main 里的解析就非常“人类”了：</p>')
start = s.index('</p>', start) + 4
end = s.index('<div class="callout warn">\n      <span class="ct">文本包不是“万能”</span>')
new_parse = r'''    <div class="code-card">
      <div class="code-head"><span class="dots"><i></i><i></i><i></i></span><span class="name">L4-B：文本命令解析</span><button class="copy-btn" type="button">复制</button></div>
      <pre><code>if (text_flag)
{
    char cmd[RX_LINE_MAX];

    __disable_irq();
    memcpy(cmd, rx_buffer, sizeof(cmd));
    text_flag = 0;
    __enable_irq();

    if (strcmp(cmd, "LED1,ON") == 0)       LED1_ON();
    else if (strcmp(cmd, "LED1,OFF") == 0) LED1_OFF();
    else if (strcmp(cmd, "LED2,ON") == 0)  LED2_ON();
    else if (strcmp(cmd, "LED2,OFF") == 0) LED2_OFF();
    else if (strncmp(cmd, "PWM,", 4) == 0) {
        int duty = atoi(&amp;cmd[4]);
        if (duty &lt; 0) duty = 0;
        if (duty &gt; 100) duty = 100;
        /* SetPwm(duty); */
    }
}</code></pre>
    </div>

'''
s = s[:start] + new_parse + s[end:]

# 6) Copy/table/SVG wording.
s = s.replace(
    "状态机：每次中断只处理 1 个字节，但“记住”整包进度",
    "状态机：每次喂入 1 个字节，但“记住”整包进度",
)
s = s.replace(
    "固定长度 HEX 包的接收状态机。每次中断只处理一个字节，状态变量记住进度。",
    "固定长度 HEX 包的接收状态机。每次处理一个字节，状态变量记住进度；输入来自 L3 的 frame 循环。",
)
s = s.replace(
    "<td><code>rx_data</code>（HAL 已放入）</td>",
    "<td><code>rx_data[i]</code> 或 <code>byte</code></td>",
)
s = s.replace(
    "<td><code>g_packet_ready</code> / <code>rx_flag</code></td>",
    "<td><code>g_packet_ready</code> / <code>text_flag</code></td>",
)

p.write_text(s, encoding="utf-8", newline="")
print("done, len", len(s))
