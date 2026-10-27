#include "bsp_key.h"
#include "gpio.h"

//uint8_t Key_GetNum(void)
//{
//    if(HAL_GPIO_ReadPin(GPIOE, Key0_Pin) == GPIO_PIN_RESET)
//    {
//        HAL_Delay(20);
//        while(HAL_GPIO_ReadPin(GPIOE, Key0_Pin) == GPIO_PIN_RESET);
//        return 1;
//    }
//    if(HAL_GPIO_ReadPin(GPIOE, Key1_Pin) == GPIO_PIN_RESET)
//    {
//        HAL_Delay(20);
//        while(HAL_GPIO_ReadPin(GPIOE, Key1_Pin) == GPIO_PIN_RESET);
//        return 2;
//    }
//    return 0;
//}
