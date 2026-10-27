#ifndef __BSP_BUZZER_H__
#define __BSP_BUZZER_H__

#include "stm32f4xx.h"                  // Device header


void Buzzer_Init(void);
void Buzzer_ON(void);
void Buzzer_OFF(void);
void Buzzer_SetFreq(uint32_t freq);


#endif

