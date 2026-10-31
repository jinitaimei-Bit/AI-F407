# -*- coding: utf-8 -*-
"""TIM Lab v2 sections 05-09."""

from tim_common import section_head, goal, key_cards, callout, table, verify, formula, code_card, code_tabs, practice


def sec_capture():
    return f'''
<section class="content-section section-anchor" id="capture">
  {section_head("05", "INPUT CAPTURE", "输入捕获：让外部信号告诉 TIM “时间到了”",
                "PWM 是 TIM 输出时间；输入捕获反过来：外部边沿到来时，硬件把当前 CNT 抄进 CCR。只要知道两次边沿之间数了多少个数，就能算周期、频率和占空比。")}
  {goal("能配置 TIM3_CH1 捕获上升沿测频率，再用 PWMI 同时测周期和高电平，并知道量程/溢出的边界。")}

  <div class="capture-visual" role="img" aria-label="输入捕获在上升沿和下降沿把 CNT 锁存到 CCR1 和 CCR2">
    <svg viewBox="0 0 820 280">
      <defs><pattern id="cap-grid" width="40" height="30" patternUnits="userSpaceOnUse"><path d="M40 0H0V30" fill="none" stroke="currentColor" stroke-width="1"/></pattern></defs>
      <rect width="820" height="280" fill="url(#cap-grid)" class="capture-grid"/>
      <path d="M40 190V70H210V190H380V70H550V190H720V70H790" class="capture-signal"/>
      <line x1="210" y1="35" x2="210" y2="210" class="capture-mark"/>
      <line x1="380" y1="35" x2="380" y2="210" class="capture-mark"/>
      <line x1="550" y1="35" x2="550" y2="210" class="capture-mark"/>
      <text x="210" y="28" text-anchor="middle" class="capture-label">上升沿 · CCR1</text>
      <text x="380" y="28" text-anchor="middle" class="capture-label">下降沿 · CCR2</text>
      <text x="550" y="28" text-anchor="middle" class="capture-label">下一个上升沿</text>
      <path d="M210 225H550" stroke="#64757b" stroke-width="1" marker-start="url(#cap-arrow)" marker-end="url(#cap-arrow)"/>
      <text x="380" y="242" text-anchor="middle">一个周期 = CCR1 + 1 个计数</text>
      <path d="M210 205H380" stroke="#e96e35" stroke-width="1" marker-start="url(#cap-arrow)" marker-end="url(#cap-arrow)"/>
      <text x="295" y="202" text-anchor="middle" class="capture-label">高电平 = CCR2 + 1</text>
      <text x="44" y="267">CNT 在上升沿被复位（Slave Reset）</text>
      <defs><marker id="cap-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="#64757b"/></marker></defs>
    </svg>
  </div>

  {key_cards([
      ("01 / 直接", "CH1 抓上升沿", "CCR1 存“两个上升沿之间的计数”，也就是周期。"),
      ("02 / 间接", "CH2 抓下降沿", "CCR2 存“上升沿到下降沿之间的计数”，也就是高电平。"),
      ("03 / 复位", "Slave Reset", "每次上升沿把 CNT 清零，这样下一次捕获值直接就是周期，不用做减法。"),
  ])}

  {formula("f<sub>signal</sub> = f<sub>CNT</sub> ÷ (CCR1 + 1)<br>Duty = (CCR2 + 1) ÷ (CCR1 + 1) × 100%",
           "以 1 MHz 计数为例：CCR1=999 表示 1000 个计数 = 1 ms，所以 f=1 kHz。<b>+1</b> 是因为 CNT 从 0 开始，CCR1 记录的是“最后一个计数值”，实际经过的计数个数是 CCR1+1。")}

  {code_tabs("cap-code", [
      {"id": "cap-freq", "label": "F103 · 测频率", "src": r"""
void IC_Init(void)
{
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3, ENABLE);
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

    GPIO_InitTypeDef gpio;
    gpio.GPIO_Mode = GPIO_Mode_IPU;      /* 输入捕获：上拉输入 */
    gpio.GPIO_Pin  = GPIO_Pin_6;          /* PA6 = TIM3_CH1 */
    gpio.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &gpio);

    TIM_InternalClockConfig(TIM3);

    TIM_TimeBaseInitTypeDef tb;
    tb.TIM_ClockDivision = TIM_CKD_DIV1;
    tb.TIM_CounterMode   = TIM_CounterMode_Up;
    tb.TIM_Period        = 65536 - 1;      /* 16 位满量程 */
    tb.TIM_Prescaler     = 72 - 1;         /* 72 MHz / 72 = 1 MHz */
    tb.TIM_RepetitionCounter = 0;
    TIM_TimeBaseInit(TIM3, &tb);

    TIM_ICInitTypeDef ic;
    ic.TIM_Channel     = TIM_Channel_1;
    ic.TIM_ICFilter    = 0xF;              /* 最强滤波，抗毛刺 */
    ic.TIM_ICPolarity  = TIM_ICPolarity_Rising;
    ic.TIM_ICPrescaler = TIM_ICPSC_DIV1;
    ic.TIM_ICSelection = TIM_ICSelection_DirectTI;
    TIM_ICInit(TIM3, &ic);

    /* 上升沿触发 Slave Reset：每次边沿把 CNT 清零 */
    TIM_SelectInputTrigger(TIM3, TIM_TS_TI1FP1);
    TIM_SelectSlaveMode(TIM3, TIM_SlaveMode_Reset);

    TIM_Cmd(TIM3, ENABLE);
}

uint32_t IC_Freq(void)
{
    return 1000000 / (TIM_GetCapture1(TIM3) + 1);
}
""", "source": "6-6输入捕获测频率/Hardware/IC.c（GPIO 已由 AF_PP 改为 IPU）", "note": "实际 6-6 把 PA6 配成 GPIO_Mode_AF_PP；输入捕获应改为 IPU/浮空输入（或复用输入），AF_PP 是输出模式，不建议照抄。"},
      {"id": "cap-pwmi", "label": "F103 · PWMI 测占空比", "src": r"""
/* CH1：上升沿，直接输入；CH2：下降沿，交叉输入 */
TIM_ICInitTypeDef ic;
TIM_ICStructInit(&ic);
ic.TIM_Channel     = TIM_Channel_1;
ic.TIM_ICFilter    = 0xF;
ic.TIM_ICPolarity  = TIM_ICPolarity_Rising;
ic.TIM_ICPrescaler = TIM_ICPSC_DIV1;
ic.TIM_ICSelection = TIM_ICSelection_DirectTI;
TIM_ICInit(TIM3, &ic);

/* 关键：PWM 输入模式会自动把 CH2 配成“下降沿 + 间接输入” */
TIM_PWMIConfig(TIM3, &ic);

TIM_SelectInputTrigger(TIM3, TIM_TS_TI1FP1);
TIM_SelectSlaveMode(TIM3, TIM_SlaveMode_Reset);
TIM_Cmd(TIM3, ENABLE);

uint32_t IC_GetFreq(void)
{
    return 1000000 / (TIM_GetCapture1(TIM3) + 1);
}

uint32_t IC_GetDuty(void)
{
    return (TIM_GetCapture2(TIM3) + 1) * 100
         / (TIM_GetCapture1(TIM3) + 1);
}
""", "source": "6-7 PWMI模式测占空比/Hardware/IC.c", "note": "TIM_PWMIConfig 会改 CH2 的极性和选择；不要再手动把 CH2 配成上升沿，否则高电平会测反。"},
      {"id": "cap-main", "label": "F103 · 自测接线", "src": r"""
int main(void)
{
    OLED_Init();
    PWM_Init();       /* PA0 输出测试 PWM */
    IC_Init();        /* PA6 捕获 */

    PWM_SetPrescaler(72 - 1);   /* 1 MHz 计数 */
    PWM_SetCompare1(50);        /* 50% 占空比 */

    OLED_ShowString(1, 1, "Freq:00000Hz");
    OLED_ShowString(2, 1, "Duty:00%");

    while (1)
    {
        OLED_ShowNum(1, 6, IC_GetFreq(), 5);
        OLED_ShowNum(2, 6, IC_GetDuty(), 2);
    }
}
""", "source": "6-6 / 6-7 的 main.c 结构", "note": "自测时用杜邦线把 PA0（PWM 输出）接到 PA6（捕获输入），共地；不要同时把 PA6 接外部信号。"},
      {"id": "cap-f407", "label": "F407 · HAL", "src": r"""
/* CubeMX: TIM3 CH1 = Input Capture direct, rising
   CH2 = Input Capture indirect, falling
   Slave Mode = Reset, Trigger = TI1FP1
   Prescaler = 84 - 1 → 1 MHz, Period = 65535 */

HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_1);
HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_2);

uint32_t period = __HAL_TIM_GET_COMPARE(&htim3, TIM_CHANNEL_1) + 1;
uint32_t high   = __HAL_TIM_GET_COMPARE(&htim3, TIM_CHANNEL_2) + 1;

uint32_t freq = 1000000 / period;
uint32_t duty = high * 100 / period;
""", "source": "F407: 84 MHz / 84 = 1 MHz；捕获值同样要 +1", "note": "如果只想测频率，CH2 可以不启动；要测占空比才需要 CH2 的下降沿。"},
  ])}

  {table(["边界", "数值（1 MHz 计数）", "说明"], [
      ["最高可测频率", "约 500 kHz", "至少需要 2 个计数才能分辨；再高就换更快的计数时钟或降低 PSC。"],
      ["最低可测频率", "约 15.26 Hz", "16 位 ARR=65535，超过 65536 个计数会溢出；更低要加大 PSC 或统计溢出次数。"],
      ["频率分辨率", "取决于 fCNT", "1 MHz 时 1 个计数 = 1 µs；测 1 kHz 信号有 0.1% 量化误差。"],
      ["滤波", "ICFilter=0xF", "最强滤波抗毛刺，但会引入延迟；高频信号要适当降低。"],
  ])}

  {callout("danger", "!", "捕获值溢出，公式就失效", "如果信号周期超过 65536 个计数，CNT 会先溢出，CCR1 不再是完整周期。此时要么增大 PSC 降低计数频率，要么在更新中断里累加溢出次数，用“溢出次数 × 65536 + CCR1”算总时间。")}

  {verify("先自测，再接外部信号", "PA0 输出 1 kHz/50%，接 PA6，OLED 应显示 1000 Hz、50%。改变 PWM 的 PSC/CCR，观察读数是否跟着变；再把 PA6 接 GND/3.3V，确认不会卡死（没有边沿时读数不变是正常的）。")}
</section>'''


def sec_encoder():
    return f'''
<section class="content-section section-anchor" id="encoder">
  {section_head("06", "ENCODER INTERFACE", "编码器接口：让 TIM 直接读出位置和方向",
                "编码器输出 A/B 两相，相差 90°。TIM 的编码器模式用硬件根据相位关系自动 CNT++/--，CPU 不需要为每个脉冲进中断；你只需要每个控制周期读一次增量。")}
  {goal("能配置 TIM3 编码器模式，读出有符号增量，并把 count/10 ms 换算成 rpm。")}

  <div class="encoder-visual">
    <svg viewBox="0 0 800 240" role="img" aria-label="编码器 A B 两相正交波形与四倍频计数">
      <defs><pattern id="encoder-grid" width="40" height="30" patternUnits="userSpaceOnUse"><path d="M40 0H0V30" fill="none" stroke="currentColor"/></pattern></defs>
      <rect width="800" height="240" fill="url(#encoder-grid)" class="chart-grid"/>
      <text x="18" y="64">A</text><path d="M55 90V35H135V90H215V35H295V90H375V35H455V90H535V35H615V90H695V35H775" class="encoder-a"/>
      <text x="18" y="144">B</text><path d="M55 170V115H95V170H175V115H255V170H335V115H415V170H495V115H575V170H655V115H735V170H775" class="encoder-b"/>
      <path d="M55 217H95V208H135V199H175V190H215V181H255V172H295V163H335V154H375V145H415V136H455V127H495V118H535V109H575V100H615V91H655V82H695V73H735V64H775" class="encoder-count"/>
      <text x="555" y="225">A/B 每个有效边沿都计数 · TI12 四倍频</text>
    </svg>
  </div>

  {key_cards([
      ("01 / 方向", "A 超前还是 B 超前", "A 超前 B → 正转，CNT++；B 超前 A → 反转，CNT--。硬件自动判断。"),
      ("02 / 四倍频", "TI12", "A、B 的上升沿和下降沿都计数，一圈的计数是单相的 4 倍，分辨率更高。"),
      ("03 / 有符号", "int16_t", "反转时 CNT 从 0 变成 65535；转成 int16_t 才是 -1、-2。"),
  ])}

  {formula("rpm = count × 60 ÷ (CPR × T)<br>1 count / 10 ms = 4.545 rpm（CPR=1320）",
           "<b>count</b> 是一个控制周期内的编码器增量（有符号），<b>CPR</b> 是每圈计数（四倍频后），<b>T</b> 是读取周期（秒）。你的工程 CPR=1320、T=0.01 s，所以 1 个 count 对应 4.545 rpm。")}

  {code_tabs("encoder-code", [
      {"id": "enc-f103", "label": "F103 · Encoder.c", "src": r"""
void Encoder_Init(void)
{
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3, ENABLE);
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

    GPIO_InitTypeDef gpio;
    gpio.GPIO_Mode = GPIO_Mode_IPU;      /* A/B 上拉输入 */
    gpio.GPIO_Pin  = GPIO_Pin_6 | GPIO_Pin_7;
    gpio.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &gpio);

    TIM_InternalClockConfig(TIM3);

    TIM_TimeBaseInitTypeDef tb;
    tb.TIM_ClockDivision = TIM_CKD_DIV1;
    tb.TIM_CounterMode   = TIM_CounterMode_Up;
    tb.TIM_Period        = 65536 - 1;    /* 尽量不让 CNT 自己溢出 */
    tb.TIM_Prescaler     = 1 - 1;        /* 编码器模式不分频 */
    tb.TIM_RepetitionCounter = 0;
    TIM_TimeBaseInit(TIM3, &tb);

    TIM_ICInitTypeDef ic;
    TIM_ICStructInit(&ic);
    ic.TIM_Channel  = TIM_Channel_1;
    ic.TIM_ICFilter = 0xF;
    TIM_ICInit(TIM3, &ic);

    ic.TIM_Channel = TIM_Channel_2;
    ic.TIM_ICFilter = 0xF;
    TIM_ICInit(TIM3, &ic);

    TIM_EncoderInterfaceConfig(TIM3, TIM_EncoderMode_TI12,
                               TIM_ICPolarity_Rising, TIM_ICPolarity_Rising);
    TIM_Cmd(TIM3, ENABLE);
}

int16_t Encoder_Get(void)
{
    int16_t count = (int16_t)TIM_GetCounter(TIM3);
    TIM_SetCounter(TIM3, 0);             /* 读后即清 */
    return count;
}
""", "source": "6-8编码器接口测速/Hardware/Encoder.c", "note": "PSC=0；ARR=65535。编码器模式下 CNT 会自行加减，不需要 TIM_ITConfig。"},
      {"id": "enc-read", "label": "F103 · 10 ms 读一次", "src": r"""
volatile int16_t SpeedCount = 0;

void TIM2_IRQHandler(void)
{
    if (TIM_GetITStatus(TIM2, TIM_IT_Update) == SET)
    {
        SpeedCount = Encoder_Get();      /* 每 10 ms 只读一次 */
        TIM_ClearITPendingBit(TIM2, TIM_IT_Update);
    }
}

int main(void)
{
    OLED_Init();
    Encoder_Init();
    Timer_Init();                        /* 6-8 的 main 漏了这一句 */
    OLED_ShowString(1, 1, "Count:");

    while (1)
    {
        OLED_ShowSignedNum(1, 7, SpeedCount, 5);
    }
}
""", "source": "6-8 的 main.c + Timer.c 组合；原来的 main 在 while 里直接读，且定义了 TIM2_IRQHandler 却没有 Timer_Init", "note": "读后即清的 Encoder_Get 一个周期只能调用一次。要么在 while 里读，要么在定时中断里读，不要两处都读。"},
      {"id": "enc-f407", "label": "F407 · HAL", "src": r"""
/* CubeMX: TIM3 → Combined Channels = Encoder Mode
   Prescaler = 0, Counter Period = 65535
   Encoder Mode = TI1 and TI2, Input Filter = 0xF */

HAL_TIM_Encoder_Start(&htim3, TIM_CHANNEL_ALL);

int16_t count = (int16_t)__HAL_TIM_GET_COUNTER(&htim3);
__HAL_TIM_SET_COUNTER(&htim3, 0);
""", "source": "F407: 启动全部通道；读取方式与 F103 等价", "note": "不要用 HAL_TIM_Base_Start 启动编码器；必须用 HAL_TIM_Encoder_Start。"},
  ])}

  <h3 class="subheading">M 法测速的精度：为什么低速会抖</h3>
  <p>每 10 ms 读一次 count，本质是“固定时间数脉冲”（M 法）。CPR=1320 时，1 个 count/10 ms 就是 4.545 rpm；如果目标 150 rpm，1 个计数的误差约 3%。低速时这个量化误差更明显。</p>
  <div class="table-wrap"><table class="param-table">
    <thead><tr><th>目标</th><th>10 ms 期望计数</th><th>1 count 误差</th><th>建议</th></tr></thead>
    <tbody>
      <tr><td>150 rpm</td><td>33</td><td>约 3%</td><td>10 ms 可接受；需要更稳可 20 ms</td></tr>
      <tr><td>30 rpm</td><td>6.6</td><td>约 15%</td><td>拉长周期，或改用 M/T 法</td></tr>
      <tr><td>5 rpm</td><td>1.1</td><td>很大</td><td>M 法不适合，改用 M/T 或更长周期</td></tr>
    </tbody>
  </table></div>

  {callout("warning", "!", "编码器读取的三个坑", "① 用 <code>uint16_t</code> 读反转值，会得到 65535 而不是 -1；② 一个周期调用两次 <code>Encoder_Get</code>，第二次读到 0；③ ARR 设得太小，CNT 在两次读取之间溢出，增量就错了。用 65535，并保证读周期内增量不超过 ±32767。")}

  {verify("手转一圈，数一数", "用手慢慢转电机一圈，累计 count 应接近 CPR（1320，四倍频后）。正转 count 为正、反转 count 为负；如果方向相反，交换 A/B 或改一个极性即可。")}
</section>'''


def sec_migration():
    return f'''
<section class="content-section section-anchor" id="migration">
  {section_head("07", "SPL → HAL + CUBEMX", "F103 到 F407：迁移的是思路，不是照抄数字",
                "F103 标准库把配置写在 C 里；F407 常用 CubeMX 生成初始化，HAL 提供句柄和启动函数。PSC/ARR/CCR 的含义完全不变，变的只是时钟数字、API 名字和代码放的位置。")}
  {goal("能把一个 10 ms 中断从 F103 SPL 迁移到 F407 HAL，并独立重算 PSC/ARR。")}

  {table(["环节", "F103 SPL", "F407 HAL + CubeMX"], [
      ["时钟", "RCC_APB1PeriphClockCmd；手动确认 TIM_CLK", "Clock Configuration 图形化；直接看 APB1 Timer clocks"],
      ["GPIO 复用", "GPIO_Mode_AF_PP + 查手册", "Pinout 选 TIMx_CHx，自动生成 AF 配置"],
      ["时基", "TIM_TimeBaseInit 填 PSC/ARR", "Parameter Settings 填 Prescaler/Counter Period"],
      ["中断", "TIM_ITConfig + NVIC_Init", "NVIC Settings 勾选；HAL_TIM_Base_Start_IT"],
      ["PWM", "TIM_OCxInit + TIM_Cmd", "HAL_TIM_PWM_Start + __HAL_TIM_SET_COMPARE"],
      ["输入捕获", "TIM_ICInit + SlaveMode", "IC 参数 + HAL_TIM_IC_Start"],
      ["编码器", "TIM_EncoderInterfaceConfig", "Combined Channels = Encoder Mode + HAL_TIM_Encoder_Start"],
      ["业务位置", "自己组织 Timer.c/main.c", "USER CODE 区，避免重新生成被覆盖"],
  ])}

  {code_tabs("migration-code", [
      {"id": "mig-f103", "label": "F103 SPL · 10 ms", "src": r"""
/* 72 MHz → 10 kHz → 100 Hz */
TIM_TimeBaseInitTypeDef tb;
tb.TIM_ClockDivision = TIM_CKD_DIV1;
tb.TIM_CounterMode   = TIM_CounterMode_Up;
tb.TIM_Period        = 100 - 1;
tb.TIM_Prescaler     = 7200 - 1;
tb.TIM_RepetitionCounter = 0;
TIM_TimeBaseInit(TIM4, &tb);

TIM_ClearFlag(TIM4, TIM_FLAG_Update);
TIM_ITConfig(TIM4, TIM_IT_Update, ENABLE);
TIM_Cmd(TIM4, ENABLE);
""", "source": "F103：TIM4 在 APB1，但 TIM_CLK=72 MHz", "note": "NVIC 配置与启动顺序见第 03 节。"},
      {"id": "mig-f407", "label": "F407 HAL · 10 ms", "src": r"""
/* CubeMX TIM4: PSC = 8400-1, ARR = 100-1, NVIC 开 */
HAL_TIM_Base_Start_IT(&htim4);

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    if (htim->Instance == TIM4) {
        /* 10 ms 任务 */
    }
}
""", "source": "F407：84 MHz / 8400 = 10 kHz；/100 = 100 Hz", "note": "HAL 的 Start 函数名按模式变化：Base/PWM/IC/Encoder，不要混。"},
      {"id": "mig-start", "label": "启动函数矩阵", "src": r"""
/* 定时中断 */  HAL_TIM_Base_Start_IT(&htim4);
/* PWM 输出 */  HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_3);
/* 输入捕获 */  HAL_TIM_IC_Start(&htim3, TIM_CHANNEL_1);
/* 编码器   */  HAL_TIM_Encoder_Start(&htim3, TIM_CHANNEL_ALL);

/* 读取 */
__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_3, 50);
uint32_t ccr = __HAL_TIM_GET_COMPARE(&htim3, TIM_CHANNEL_1);
int16_t  cnt = (int16_t)__HAL_TIM_GET_COUNTER(&htim3);
""", "source": "HAL 的启动/读取宏；模式与函数必须对应", "note": "用错启动函数，外设可能配置了但输出/捕获不工作。"},
  ])}

  <h3 class="subheading">同一功能，两套参数</h3>
  {table(["功能", "F103 · TIM_CLK 72 MHz", "F407 · TIM_CLK 84 MHz", "检查点"], [
      ["10 ms 更新", "<code>PSC=7199 · ARR=99</code>", "<code>PSC=8399 · ARR=99</code>", "两板都是 100 Hz"],
      ["20 kHz PWM", "<code>PSC=35 · ARR=99</code>", "<code>PSC=41 · ARR=99</code>", "两板都是 2 MHz 计数"],
      ["50 Hz 舵机", "<code>PSC=71 · ARR=19999</code>", "<code>PSC=83 · ARR=19999</code>", "两板都是 1 MHz 计数"],
      ["输入捕获 1 MHz", "<code>PSC=71 · ARR=65535</code>", "<code>PSC=83 · ARR=65535</code>", "计数分辨率 1 µs"],
      ["编码器", "<code>PSC=0 · ARR=65535</code>", "<code>PSC=0 · ARR=65535</code>", "不需要按主频改"],
  ])}

  {callout("warning", "↗", "迁移顺序：一次只验证一个功能", "先让 10 ms 中断亮灯/翻转 GPIO，再让 PWM 出波形，再接编码器读方向，最后才闭环。一次性把三个都打开，出问题时你无法判断是时钟、引脚、启动函数还是 PID。")}

  {verify("先算，再测，再换板", "在 F407 上先不接负载：翻转 GPIO 测 10 ms；PWM 测 20 kHz；编码器手转看正负。三个都通过，再复制 PID 参数。")}
</section>'''


def sec_pid():
    return f'''
<section class="content-section section-anchor" id="pid">
  {section_head("08", "CLOSED-LOOP CONTROL", "PID 闭环：三个 TIM 组成一个完整的控制回路",
                "TIM4 提供固定 10 ms 节拍，TIM3 编码器提供反馈，TIM2 PWM 提供执行量。PID 只是中间那三行算术；没有稳定的 T，参数就没有意义。")}
  {goal("看懂 Control_Loop 的调用链，能解释为什么采样周期必须固定，并知道调参前先验证什么。")}

  <div class="closed-loop" role="img" aria-label="目标转速经 PID 计算后输出 PWM 驱动电机，编码器反馈速度形成闭环">
    <div class="loop-setpoint"><small>目标</small><strong>120 rpm</strong><span>26.4 count / 10 ms</span></div>
    <div class="loop-symbol">−<i>+</i></div>
    <div class="loop-process teal"><small>TIM4 · 100 Hz</small><strong>PID_Update</strong><span>Kp / Ki / Kd</span></div>
    <div class="loop-process orange"><small>输出 ±100%</small><strong>Motor_SetSpeed</strong><span>TIM2_CH3 · PWM</span></div>
    <div class="loop-process"><small>被控对象</small><strong>直流电机</strong><span>真实转速</span></div>
    <div class="loop-feedback"><strong>TIM3 编码器接口</strong><span>每 10 ms 读取 count → rpm</span><i>反馈</i></div>
  </div>

  {code_tabs("pid-code", [
      {"id": "pid-chain", "label": "调用链 · main + Timer", "src": r"""
/* main.c：注册 10 ms 回调，再启动 TIM4 */
Timer_SetCallback(Control_Loop);
Timer_Init();
Control_Init();

/* System/Timer.c：TIM4 中断里调用注册的函数 */
void TIM4_IRQHandler(void)
{
    if (TIM_GetITStatus(TIM4, TIM_IT_Update) == SET)
    {
        Timer_Tick++;
        if (Timer_Callback != 0) Timer_Callback();
        TIM_ClearITPendingBit(TIM4, TIM_IT_Update);
    }
}
""", "source": "算法1 - 0 PID / User/main.c + System/Timer.c", "note": "回调注册的是函数名 Control_Loop，不是 Control_Loop()；中断里只做短任务。"},
      {"id": "pid-loop", "label": "Control_Loop · 三行核心", "src": r"""
void Control_Loop(void)
{
    float measure = (float)Encoder_Get();     /* ① 读反馈：这一拍计数 */
    Ctrl_SpeedRpm = measure * CTRL_COUNT_TO_RPM;

    if (Ctrl_Enabled == 0) return;            /* 开环/停止：不干预 */

    float target = Ctrl_TargetRpm * CTRL_RPM_TO_COUNT;
    float output = PID_Update(&Ctrl_PID, target, measure);  /* ② 算 PID */
    Motor_SetSpeed((int8_t)output);           /* ③ 写执行器 */
}
""", "source": "Control/Control.c：真实代码还包含状态、限幅、观测变量", "note": "这三行就是闭环；其余代码主要做单位换算、状态管理和安全保护。"},
      {"id": "pid-core", "label": "PID_Update · 核心公式", "src": r"""
/* 位置式 PID：每一拍直接算“输出应该是多少” */
error = target - measure;

p_term = Kp * error;                                  /* P */
integral_next = integral + Ki * error * dt;            /* I */
d_term = -Kd * (measure - prev_measure) / dt;          /* D（微分先行） */
output = p_term + integral_next + d_term;              /* 三项相加 */

output = clamp(output, OutMin, OutMax);                 /* 输出限幅 */
integral = clamp(integral_next, IMin, IMax);            /* 积分限幅 */
""", "source": "Control/PID.c 的简化版；完整版还有死区、抗饱和、微分滤波", "note": "dt 必须等于真实的中断周期 10 ms；改 PSC/ARR 后要同步改 PID 的 SampleTime。"},
      {"id": "pid-motor", "label": "执行器 · Motor", "src": r"""
void Motor_SetSpeed(int8_t speed)
{
    if (speed > 0) {
        GPIO_SetBits(GPIOA, GPIO_Pin_4);
        GPIO_ResetBits(GPIOA, GPIO_Pin_5);
        PWM_SetCompare3(speed);        /* 0…100 */
    } else {
        GPIO_SetBits(GPIOA, GPIO_Pin_5);
        GPIO_ResetBits(GPIOA, GPIO_Pin_4);
        PWM_SetCompare3(-speed);
    }
}
""", "source": "6-5 / 算法1 - 0 PID 的 Motor.c", "note": "PID 输出限幅 ±100，正好对应 PWM 的 0…100；量纲对齐能省掉很多低级错误。"},
  ])}

  {formula("e[k] = target − measure<br>P = Kp·e[k]<br>I = I + Ki·e[k]·T<br>D = −Kd·(measure[k]−measure[k−1]) / T",
           "积分乘 <b>T</b>，微分除 <b>T</b>。T 不固定，同一组 Kp/Ki/Kd 就会时好时坏。TIM4 的 10 ms 中断提供的就是这个“固定 T”。")}

  {table(["TIM", "作用", "配置", "验证"], [
      ["TIM4", "10 ms 控制节拍", "PSC=7199, ARR=99, 更新中断", "GPIO 翻转周期 20 ms"],
      ["TIM3", "编码器反馈", "Encoder TI12, PSC=0, ARR=65535", "手转一圈约 1320 count"],
      ["TIM2_CH3", "PWM 执行量", "PSC=35, ARR=99, 20 kHz", "CCR 0…100 对应占空比"],
  ])}

  <h3 class="subheading">调参顺序：先安全，再 P，再 I，最后 D</h3>
  <ol class="tuning-flow">
    <li><span>0</span><div><strong>开环检查</strong><p>轮子架空、可随时断电；确认 PWM 方向、编码器正负号、CPR 和 rpm 显示正确。</p></div></li>
    <li><span>P</span><div><strong>先让系统有响应</strong><p>从小目标开始，观察 P 对响应和稳态误差的影响，不要一开始追大超调。</p></div></li>
    <li><span>I</span><div><strong>再消除稳态误差</strong><p>逐步加 Ki，盯住积分项和输出限幅；目标超过电机能力时先改目标。</p></div></li>
    <li><span>D</span><div><strong>最后按噪声微调</strong><p>编码器量化噪声会被微分放大；工程里已有 α=0.3 滤波与微分先行，Kd 不要大。</p></div></li>
    <li><span>✓</span><div><strong>阶跃 + 负载验收</strong><p>记录上升时间、超调、稳态误差、饱和恢复；每次只改一个参数。</p></div></li>
  </ol>

  {callout("danger", "!", "不要先复制 PID 参数，再怀疑硬件", "换电机、换轮径、换 CPR、换控制周期，都会改变输入输出量纲。先把 10 ms、PWM、编码器三个基础实验分别验证，再开闭环。")}

  {verify("闭环前必须通过的 4 项", "① 10 ms 中断准确；② PWM 20 kHz 且方向正确；③ 编码器正转 count 为正、反转 count 为负；④ 开环给固定 PWM 时转速稳定。四项都过，再调 PID。")}
</section>'''


def sec_debug():
    return f'''
<section class="content-section section-anchor" id="debug">
  {section_head("09", "VERIFY, THEN INTEGRATE", "调试与验收：按信号链定位，不靠猜",
                "TIM 的问题通常分四层：时钟、配置、引脚、业务。按“先能量到、再能读到、最后能控制”的顺序查，比盯着代码猜快得多。")}
  {goal("能用 GPIO 翻转、CCR 读取、状态检查三种手段，定位“不进中断/频率不对/PWM 没波形/编码器反向”四类问题。")}

  {table(["层级", "你要验证什么", "最快手段"], [
      ["时钟", "TIM_CLK 到底是多少", "看 CubeMX Clock Configuration / 查 RCC 树"],
      ["配置", "PSC/ARR 是否算错", "计算器 + 读回寄存器/句柄"],
      ["引脚", "复用、通道、焊接", "示波器/逻辑分析仪看波形"],
      ["业务", "中断/回调/读取顺序", "GPIO 翻转、计数、断点"],
  ])}

  {code_tabs("debug-code", [
      {"id": "dbg-isr", "label": "验证中断", "src": r"""
void TIM2_IRQHandler(void)
{
    if (TIM_GetITStatus(TIM2, TIM_IT_Update) == SET)
    {
        GPIO_WriteBit(GPIOA, GPIO_Pin_5,
            (BitAction)(1 - GPIO_ReadOutputDataBit(GPIOA, GPIO_Pin_5)));
        TIM_ClearITPendingBit(TIM2, TIM_IT_Update);
    }
}
/* 预期：PA5 方波周期 = 2 × 定时周期 */
""", "source": "调试用；确认后删除或改成置标志", "note": "不要用 OLED 刷新来估周期，软件 I2C 的时间远大于 10 ms。"},
      {"id": "dbg-pwm", "label": "验证 PWM", "src": r"""
/* 先设 50% 固定占空比，排除变量 */
TIM_SetCompare3(TIM2, 50);

/* 读回 CCR，确认真的写进去了 */
uint16_t ccr = TIM_GetCapture3(TIM2);   /* 输出模式下读 CCR3 */
""", "source": "SPL：输出模式读 CCR 用 TIM_GetCapturex；HAL 用 __HAL_TIM_GET_COMPARE", "note": "如果 CCR 对但引脚没波形，查 GPIO 复用/通道号/启动函数。"},
      {"id": "dbg-enc", "label": "验证编码器", "src": r"""
int16_t a = (int16_t)TIM_GetCounter(TIM3);
Delay_ms(10);
int16_t b = (int16_t)TIM_GetCounter(TIM3);
int16_t delta = b - a;                 /* 正转应为正，反转应为负 */
""", "source": "临时调试：不清零，直接看差值", "note": "注意 10 ms 内增量不要超过 ±32767；正常电机远小于这个值。"},
      {"id": "dbg-hal", "label": "HAL 状态检查", "src": r"""
if (HAL_TIM_Base_Start_IT(&htim4) != HAL_OK) {
    Error_Handler();                   /* 启动失败：时钟/句柄/状态 */
}

/* 读回实际参数 */
uint32_t psc = __HAL_TIM_GET_PRESCALER(&htim4);
uint32_t arr = __HAL_TIM_GET_AUTORELOAD(&htim4);
""", "source": "HAL：启动函数有返回值，不要忽略", "note": "如果返回 HAL_ERROR，先查 MX_TIM4_Init 是否调用、时钟是否开。"},
  ])}

  <div class="debug-matrix">
    <article><span class="debug-id">01</span><h3>完全不进中断</h3><ul><li>TIM 时钟 / NVIC 是否使能</li><li>是否调用 TIM_Cmd / HAL_TIM_Base_Start_IT</li><li>IRQHandler 名称是否与向量表一致</li><li>是否忘记清 UIF，或初始化就进了一次</li></ul></article>
    <article><span class="debug-id">02</span><h3>频率不对</h3><ul><li>TIM_CLK 取的是 PCLK 还是定时器时钟</li><li>PSC/ARR 是否都考虑了 +1</li><li>是否重复初始化/被其他模块改写</li><li>用 GPIO 翻转测，不要用 Delay 估</li></ul></article>
    <article><span class="debug-id">03</span><h3>PWM 无波形/电机异常</h3><ul><li>GPIO 复用、通道号、定时器实例是否一致</li><li>是否调用 PWM Start / 输出使能</li><li>CCR 是否超过 ARR+1、极性是否反</li><li>驱动电源、共地、电机规格</li></ul></article>
    <article><span class="debug-id">04</span><h3>编码器/PID 越调越乱</h3><ul><li>先开环确认反馈符号与 rpm 换算</li><li>T 是否与实际中断周期一致</li><li>Encoder_Get 是否每周期只调用一次</li><li>观察 P/I/D 和输出饱和，不盲目加参数</li></ul></article>
  </div>

  <div class="acceptance-board">
    <div><p class="mini-label">最终验收</p><h3>能独立讲清并做到这 8 件事，才算真正掌握 TIM</h3></div>
    <ol>
      <li><span>1</span>根据时钟树计算 PSC、ARR，并解释两个 +1</li>
      <li><span>2</span>不用 Delay，建立可靠的 10 ms 中断</li>
      <li><span>3</span>用 ARR 决定 PWM 频率，用 CCR 改变占空比</li>
      <li><span>4</span>用输入捕获测频率/占空比，并说出量程</li>
      <li><span>5</span>用编码器接口读出有符号增量与 rpm</li>
      <li><span>6</span>在 SPL 与 HAL 之间迁移并重算参数</li>
      <li><span>7</span>解释固定 T、量纲、限幅与 PID 的关系</li>
      <li><span>8</span>用示波器/GPIO 翻转定位一层一层的问题</li>
    </ol>
  </div>

  <h3 class="subheading">三个练习（从“抄”到“改”）</h3>
  {practice([
      ("把 6-1 改成严格 1 s", "把 ARR 从 10000 改成 9999，重新测 OLED 计数；再用计算器解释为什么。验收：1 分钟内误差可预测。"),
      ("把 6-3 的 1 kHz 改成 20 kHz", "只改 PSC/ARR，保持 100 档占空比；用示波器确认频率和占空比。验收：能说出改了哪两个寄存器、为什么。"),
      ("把 6-6 的捕获接到 6-3 的 PWM", "PA0 接 PA6，测 1 kHz/50%；再把 PA6 接 3.3V/GND，观察读数是否合理。验收：能解释“没有边沿时读数为什么不变”。"),
  ])}

  <h3 class="subheading">一页速查</h3>
  <div class="comparison-table-wrap"><table class="cheat-table">
    <thead><tr><th>你要</th><th>关键配置</th><th>启动/读取</th><th>公式</th></tr></thead>
    <tbody>
      <tr><th>10 ms 中断</th><td>PSC=7199, ARR=99, UIE, NVIC</td><td><code>TIM_Cmd</code> / <code>HAL_TIM_Base_Start_IT</code></td><td><code>f=72M/(PSC+1)/(ARR+1)</code></td></tr>
      <tr><th>PWM</th><td>PSC/ARR 定频率，CCR 定占空比</td><td><code>TIM_OCxInit</code> / <code>HAL_TIM_PWM_Start</code></td><td><code>Duty=CCR/(ARR+1)</code></td></tr>
      <tr><th>测频率</th><td>IC1 上升沿 + Slave Reset</td><td><code>TIM_GetCapture1</code> / <code>__HAL_TIM_GET_COMPARE</code></td><td><code>f=fCNT/(CCR1+1)</code></td></tr>
      <tr><th>测占空比</th><td>PWMI：CH1 上升 + CH2 下降</td><td>读 CCR1/CCR2</td><td><code>Duty=(CCR2+1)/(CCR1+1)</code></td></tr>
      <tr><th>编码器</th><td>TI12，PSC=0，ARR=65535</td><td><code>TIM_GetCounter</code> / <code>__HAL_TIM_GET_COUNTER</code></td><td><code>rpm=count*60/(CPR*T)</code></td></tr>
    </tbody>
  </table></div>

  <div class="finish-note"><svg viewBox="0 0 36 36" aria-hidden="true"><path d="M3 21h6V11h6v17h6V6h12"/></svg><p><strong>下一步建议</strong>回到你的工程，只改一个参数并预测结果：先把 6-1 的 ARR 改 1，再把 6-3 的 PSC 改一倍，最后把 6-6 的捕获接到 6-3 的 PWM。每次只改一个变量，记录波形和读数。</p></div>
</section>'''
