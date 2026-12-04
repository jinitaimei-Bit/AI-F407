/* 不带 do-while 的多语句宏，放进裸 if 里 —— 收集编译器的原话 */
int main(void)
{
    int led = 0, log_on = 0;
#define BLINK_BAD() { led = 1; log_on = 1; }
    if (led == 0)
        BLINK_BAD();          /* expands to { ... };  -- the ; becomes a stray statement */
    else
        log_on = 0;
    return led + log_on;
}
