#include <stdio.h>
#include "usart.h"

/* main.c 看不见 usart.c 的内容，只看见 usart.h 里的声明 */
int main(void)
{
    usart_init(115200);
    printf("g_usart_rx_sta = %u   (defined in usart.c, declared in usart.h)\n", g_usart_rx_sta);

    for (int i = 0; i < 3; i++) {
        uint8_t byte = usart_poll_byte();
        printf("received byte %u, g_usart_rx_sta = %u\n", byte, g_usart_rx_sta);
    }
    return 0;
}
