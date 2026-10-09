#ifndef __LED_H
#define __LED_H

#include "stm32f4xx.h"                  // Device header

//封装
#define LED_CLOCK_RCC	RCC_AHB1Periph_GPIOF
#define LED_PORT		GPIOF
#define LED0_PIN		GPIO_Pin_9

#define LED1_PIN		GPIO_Pin_10


void LED_Init(void);
void LED0_ON(void);
void LED0_OFF(void);
void LED0_Toggle(void);

void LED1_ON(void);
void LED1_OFF(void);
void LED1_Toggle(void);


#endif
