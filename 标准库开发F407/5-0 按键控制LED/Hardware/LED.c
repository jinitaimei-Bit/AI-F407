#include "LED.h"

void LED_Init(void)
{
	//开启时钟AHB总线 
	RCC_AHB1PeriphClockCmd(LED_CLOCK_RCC, ENABLE);
	
	//配置结构体成员
	GPIO_InitTypeDef GPIO_InitStructure;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_OUT;	//输出模式
	GPIO_InitStructure.GPIO_OType = GPIO_OType_PP;	//推挽输出
	GPIO_InitStructure.GPIO_Pin = LED0_PIN | LED1_PIN;			
	GPIO_InitStructure.GPIO_PuPd = GPIO_PuPd_UP;	//上拉
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_100MHz;
	GPIO_Init(LED_PORT, &GPIO_InitStructure);
	
	GPIO_SetBits(LED_PORT, LED0_PIN | LED1_PIN);	//置高电平
}

//点亮LED
void LED0_ON(void)
{
	GPIO_ResetBits(LED_PORT, LED0_PIN);
}

//熄灭LED
void LED0_OFF(void)
{
	GPIO_SetBits(LED_PORT, LED0_PIN);
}

//翻转LED的状态
void LED0_Toggle(void)
{
	if(GPIO_ReadOutputDataBit(LED_PORT, LED0_PIN) == SET)
	{
		GPIO_ResetBits(LED_PORT, LED0_PIN);
	}
	else
	{
		GPIO_SetBits(LED_PORT, LED0_PIN);
	}
}

//点亮LED
void LED1_ON(void)
{
	GPIO_ResetBits(LED_PORT, LED1_PIN);
}

//熄灭LED
void LED1_OFF(void)
{
	GPIO_SetBits(LED_PORT, LED1_PIN);
}

//翻转LED的状态
void LED1_Toggle(void)
{
	if(GPIO_ReadOutputDataBit(LED_PORT, LED1_PIN) == SET)
	{
		GPIO_ResetBits(LED_PORT, LED1_PIN);
	}
	else
	{
		GPIO_SetBits(LED_PORT, LED1_PIN);
	}
}


