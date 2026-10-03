#include "stm32f4xx.h"

typedef unsigned int u32;

void SystemInit(void)
{
	
}

void delay(u32 i)
{
	while(i--);
}

int main()
{
	
	RCC_AHB1ENR |= 1<<5;
	GPIOF_MODER= (1<<(2*9));
	
	while(1)
	{
		GPIOF_BSRR=(1<<(16+9));
		delay(0XFFFFF);
		GPIOF_BSRR=(1<<(9));
		delay(0XFFFFF);
	}
}





