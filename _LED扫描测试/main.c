/*==============================================================================
 *  GPIO 端口扫描测试程序  ---  用于定位 LED 到底接在哪个端口
 *------------------------------------------------------------------------------
 *  原理：
 *    依次把 GPIOA~GPIOG 每个端口全部 16 个引脚都配成推挽输出，
 *    然后该端口全体引脚 一起翻转：先全部输出低(共阳接法会点亮)，再全部输出高。
 *    每个端口扫描 8 秒，端口切换时快速闪烁 3 次作为分界提示。
 *
 *  用法：
 *    1. 下载运行后，盯住 LED 看哪个时间段亮/闪
 *    2. 按下表对准时刻，就能知道 LED 接在哪个端口：
 *
 *        第 1 段  = GPIOA (PA0~PA15)
 *        第 2 段  = GPIOB
 *        第 3 段  = GPIOC
 *        第 4 段  = GPIOD
 *        第 5 段  = GPIOE
 *        第 6 段  = GPIOF      <-- 你原来的代码点的是 PF9
 *        第 7 段  = GPIOG
 *        然后循环重复
 *
 *    3. 如果 7 个端口全部扫完，8 个灯一个都不亮，
 *       说明 LED 的负极（J10 排针）根本没有接到 MCU，
 *       需要检查板上是否有跳线帽/排线把 J10 连到 MCU。
 *
 *  注意：本程序会同时把 16 个引脚都设为输出，仅用于诊断，不要长期使用。
 *============================================================================*/

#define PERIPH_BASE      0x40000000UL
#define AHB1PERIPH_BASE  (PERIPH_BASE + 0x00020000UL)

#define RCC_BASE         (AHB1PERIPH_BASE + 0x3800UL)
#define RCC_AHB1ENR      (*(volatile unsigned int *)(RCC_BASE + 0x30UL))

#define GPIOA_BASE       (AHB1PERIPH_BASE + 0x0000UL)
#define GPIOB_BASE       (AHB1PERIPH_BASE + 0x0400UL)
#define GPIOC_BASE       (AHB1PERIPH_BASE + 0x0800UL)
#define GPIOD_BASE       (AHB1PERIPH_BASE + 0x0C00UL)
#define GPIOE_BASE       (AHB1PERIPH_BASE + 0x1000UL)
#define GPIOF_BASE       (AHB1PERIPH_BASE + 0x1400UL)
#define GPIOG_BASE       (AHB1PERIPH_BASE + 0x1800UL)
#define GPIOH_BASE       (AHB1PERIPH_BASE + 0x1C00UL)

#define GPIO_MODER(g)    (*(volatile unsigned int *)((g) + 0x00UL))
#define GPIO_OTYPER(g)   (*(volatile unsigned int *)((g) + 0x04UL))
#define GPIO_OSPEEDR(g)  (*(volatile unsigned int *)((g) + 0x08UL))
#define GPIO_PUPDR(g)    (*(volatile unsigned int *)((g) + 0x0CUL))
#define GPIO_BSRR(g)     (*(volatile unsigned int *)((g) + 0x18UL))

typedef unsigned int u32;

void SystemInit(void)
{
}

void delay(u32 i)
{
	while(i--);
}

/* 把指定端口的 16 个引脚全部配置为推挽输出 */
void PortOutAll(u32 gpioBase)
{
	GPIO_MODER(gpioBase)   = 0x55555555UL;	/* 每个引脚 2 位 = 01(输出) */
	GPIO_OTYPER(gpioBase)  = 0x00000000UL;	/* 推挽输出 */
	GPIO_OSPEEDR(gpioBase) = 0xFFFFFFFFUL;	/* 最高速度 */
	GPIO_PUPDR(gpioBase)   = 0x00000000UL;	/* 无上下拉 */
}

/* 整个端口 16 个引脚一起输出低电平（共阳 LED 会点亮） */
void PortAllLow(u32 gpioBase)
{
	GPIO_BSRR(gpioBase) = 0xFFFF0000UL;		/* 高 16 位写 1 = 复位对应引脚 */
}

/* 整个端口 16 个引脚一起输出高电平 */
void PortAllHigh(u32 gpioBase)
{
	GPIO_BSRR(gpioBase) = 0x0000FFFFUL;		/* 低 16 位写 1 = 置位对应引脚 */
}

int main(void)
{
	u32 ports[7];
	int i, k;

	ports[0] = GPIOA_BASE;
	ports[1] = GPIOB_BASE;
	ports[2] = GPIOC_BASE;
	ports[3] = GPIOD_BASE;
	ports[4] = GPIOE_BASE;
	ports[5] = GPIOF_BASE;
	ports[6] = GPIOG_BASE;

	/* 使能 GPIOA~GPIOG 的时钟：RCC_AHB1ENR 的 bit0 ~ bit6 */
	RCC_AHB1ENR |= 0x0000007FUL;

	/* 依次初始化 7 个端口 */
	for(i = 0; i < 7; i++)
	{
		PortOutAll(ports[i]);
	}

	while(1)
	{
		for(i = 0; i < 7; i++)
		{
			/* 端口分界提示：快速闪烁 3 次 */
			for(k = 0; k < 3; k++)
			{
				PortAllLow(ports[i]);
				delay(0x60000);
				PortAllHigh(ports[i]);
				delay(0x60000);
			}

			/* 本端口慢速闪烁约 8 秒 */
			for(k = 0; k < 20; k++)
			{
				PortAllLow(ports[i]);
				delay(0xA0000);
				PortAllHigh(ports[i]);
				delay(0xA0000);
			}
		}
	}
}
