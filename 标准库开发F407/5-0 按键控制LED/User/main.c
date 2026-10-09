#include "stm32f4xx.h"
#include "LED.h"

int main()
{
	LED_Init();
	
	while(1)
	{
		LED_ON();
	}
}


