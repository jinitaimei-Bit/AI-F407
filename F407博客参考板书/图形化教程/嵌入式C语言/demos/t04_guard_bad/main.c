#include "led.h"
#include "led.h"   /* included twice on purpose */
#include <stdio.h>
void led_on(void){ g_led.on = 1; }
int main(void){ led_on(); printf("g_led.on = %d\n", g_led.on); return 0; }
