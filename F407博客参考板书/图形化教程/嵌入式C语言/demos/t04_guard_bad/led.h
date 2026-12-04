/* no guard at all */
typedef struct { int on; } led_state_t;
static led_state_t g_led = { 0 };
void led_on(void);

