#include "usart.h"
#include <stdio.h>
void a(void);
int main(void){ a(); printf("g_usart_rx_sta = %u\n", g_usart_rx_sta); return 0; }
