#ifndef __BSP_LED_H__
#define __BSP_LED_H__

#include "stm32f4xx_hal.h"


void LED_Init(void);

void LED1_ON(void);
void LED1_OFF(void);
void LED2_ON(void);
void LED2_OFF(void);
void LED1_Toggle(void);
void LED2_Toggle(void);


#endif // __BSP_LED_H__
