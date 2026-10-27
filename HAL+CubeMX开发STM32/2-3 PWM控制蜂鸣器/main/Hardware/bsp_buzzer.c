#include "bsp_buzzer.h"
#include "tim.h"


#define BUZZER_TIM				(&htim13)
#define BUZZER_CH					TIM_CHANNEL_1
#define BUZZER_CNT_CLK		1000000UL

void Buzzer_Init(void)
{
	__HAL_TIM_SET_COMPARE(BUZZER_TIM, BUZZER_CH, 0);
	HAL_TIM_PWM_Start(BUZZER_TIM, BUZZER_CH);
}

void Buzzer_ON(void)
{
	Buzzer_SetFreq(2000);
}

void Buzzer_OFF(void)
	
{
	__HAL_TIM_SET_COMPARE(BUZZER_TIM, BUZZER_CH, 0);
}

void Buzzer_SetFreq(uint32_t freq)
{
	uint32_t arr;
	
	if(freq < 100)	freq = 100;
	if(freq > 2000)	freq = 2000;
	
	arr = BUZZER_CNT_CLK / freq;
	__HAL_TIM_SET_AUTORELOAD(BUZZER_TIM, arr - 1);
	__HAL_TIM_SET_COMPARE(BUZZER_TIM, BUZZER_CH, arr / 2); 
}


