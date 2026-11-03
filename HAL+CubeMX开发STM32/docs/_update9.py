# -*- coding: utf-8 -*-
from pathlib import Path

p = Path("docs/USART串口通信图解教程.html")
s = p.read_text(encoding="utf-8")

s = s.replace("g_packet_ready", "cmd_flag")
s = s.replace("packet_ready", "cmd_flag")

# Fix table row that now has cmd_flag twice.
s = s.replace(
    "<td><code>cmd_flag</code> / <code>cmd_flag</code></td>",
    "<td><code>cmd_flag</code></td>",
)

# L3/L4 handshake wording.
s = s.replace(
    "L3 的 <code>rx_flag</code> 是“DMA 收到一整块”；L4 的 <code>cmd_flag</code> / <code>cmd_flag</code> 是“数据包/一行解析好了”。",
    "L3 的 <code>rx_flag</code> 是“DMA 收到一整块”；L4 的 <code>cmd_flag</code> 是“数据包/一行解析好了”。",
)

# Error-callback / critical-section snippets: unify to rx_data/rx_flag/rx_buffer.
s = s.replace(
    "/* HAL_UARTEx_ReceiveToIdle_DMA(huart, rx_dma, sizeof(rx_dma)); */",
    "/* HAL_UARTEx_ReceiveToIdle_DMA(huart, rx_data, sizeof(rx_data)); */",
)
s = s.replace(
    '''__disable_irq();
uint16_t n = rx_len;
memcpy(local, rx_buf, n);
rx_ready = 0;
__enable_irq();''',
    '''__disable_irq();
uint16_t n = rx_len;
memcpy(rx_buffer, rx_data, n);
rx_flag = 0;
__enable_irq();''',
)

p.write_text(s, encoding="utf-8", newline="")
print("done, len", len(s))
