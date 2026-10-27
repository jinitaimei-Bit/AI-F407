#include "bsp_led.h"
#include "gpio.h"

// void LED_OffAll(const uint16_t LEDs[], uint8_t size)
// {
//    for(uint8_t i = 0; i < size; i++)
//    {
//         HAL_GPIO_WritePin(GPIOF, LEDs[i], GPIO_PIN_SET);
//    }
// }

// void LED_ON(uint16_t LED)
// {
//     HAL_GPIO_WritePin(GPIOF, LED, GPIO_PIN_RESET);
// }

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
