#ifndef _LED_H
#define _LED_H
typedef struct { int on; } led_state_t;
static led_state_t g_led = { 0 };
void led_on(void);
#endif
