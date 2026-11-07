#include "bsp_led.h"
#include "gpio.h"

void LED_Init(void)
{
    HAL_GPIO_WritePin(GPIOF, LED1_Pin | LED2_Pin, GPIO_PIN_SET);
}

void LED1_ON(void)
{
    HAL_GPIO_WritePin(GPIOF, LED1_Pin, GPIO_PIN_RESET);
}
void LED1_OFF(void)
{
    HAL_GPIO_WritePin(GPIOF, LED1_Pin, GPIO_PIN_SET);
}
void LED2_ON(void)
{
    HAL_GPIO_WritePin(GPIOF, LED2_Pin, GPIO_PIN_RESET);
}
void LED2_OFF(void)
{
    HAL_GPIO_WritePin(GPIOF, LED2_Pin, GPIO_PIN_SET);
}

void LED1_Toggle(void)
{
    HAL_GPIO_TogglePin(GPIOF, LED1_Pin);
}
void LED2_Toggle(void)
{
    HAL_GPIO_TogglePin(GPIOF, LED2_Pin);
}
