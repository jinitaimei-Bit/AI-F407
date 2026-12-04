#include <stdio.h>

#define SYS_SUPPORT_OS   0
#define LOG_LEVEL        2
#define BOARD_F407       1

int main(void)
{
    printf("compiled in: bare-metal mode\n");

#if SYS_SUPPORT_OS
    printf("  [OS] critical section guard enabled\n");   /* 整段被丢弃，不产生机器码 */
#endif

#if LOG_LEVEL >= 1
    printf("  LOG_LEVEL>=1 : errors visible\n");
#endif
#if LOG_LEVEL >= 2
    printf("  LOG_LEVEL>=2 : info visible\n");
#endif
#if LOG_LEVEL >= 3
    printf("  LOG_LEVEL>=3 : verbose -- you will NOT see this line\n");
#endif

#if defined(BOARD_F103)
    printf("  target: STM32F103\n");
#elif defined(BOARD_F407)
    printf("  target: STM32F407\n");
#else
    printf("  target: unknown\n");
#endif

#ifdef DEBUG
    printf("  debug printf: %d\n", 42);
#endif
    return 0;
}
