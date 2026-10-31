# -*- coding: utf-8 -*-
"""TIM Lab v2 sections 00-04."""

from tim_common import section_head, goal, key_cards, callout, table, mode_map, verify, formula, code_card, code_tabs


def sec_map():
    return f'''
<section class="content-section section-anchor" id="map">
  {section_head("00", "START HERE / ONE MODEL", "一张地图：TIM 的四条路，都从同一个计数器出发",
                "TIM 看起来有很多模式，其实只是在同一个“时钟 → PSC → CNT → ARR”的计数器上，接了四种不同的“出口”。先把这张图画出来，后面的寄存器就不会散。")}
  {goal("知道 PSC、CNT、ARR、CCR 各自管什么，并能说出“中断、PWM、输入捕获、编码器”分别用了哪条出口。")}

  <div class="callout important"><span class="callout-mark">1</span><div><strong>一句话抓住 TIM</strong><p><b>PSC</b> 决定“数多快”，<b>ARR</b> 决定“数到哪”，<b>CNT</b> 是当前数到几，<b>CCR</b> 是“比较/捕获”的参考值。更新事件、PWM、输入捕获、编码器，都是这四个数的不同组合。</p></div></div>

  {mode_map([
      ("UPDATE", "定时中断", "CNT 数到 ARR → 更新事件 → 中断。用来建立固定节拍，例如 10 ms 控制周期。", "TIM_IT_Update / HAL_TIM_Base_Start_IT"),
      ("PWM", "PWM 输出", "CNT 与 CCR 比较 → 引脚翻转。ARR 管频率，CCR 管占空比。", "TIM_OCxInit / HAL_TIM_PWM_Start"),
      ("CAPTURE", "输入捕获", "外部边沿到来 → 把 CNT 锁存进 CCR。用两次捕获算周期/高电平。", "TIM_ICInit / HAL_TIM_IC_Start"),
      ("ENCODER", "编码器接口", "A/B 两相边沿 → 硬件自动 CNT++/--。直接得到位置和方向。", "TIM_EncoderInterfaceConfig / HAL_TIM_Encoder_Start"),
  ])}

  {key_cards([
      ("01 / 不是延时", "TIM 是硬件计数器", "Delay 是 CPU 空转；TIM 数数时 CPU 可以处理别的事。到点后可以产生中断，也可以直接改变引脚。"),
      ("02 / 三个数", "PSC、ARR、CCR", "PSC 和 ARR 决定时间基准；CCR 只在 PWM/捕获里有意义。先算时基，再谈波形。"),
      ("03 / 先算再写", "不要背参数", "先写目标：频率/周期是多少 → 反推 PSC、ARR → 再写代码。参数表只是计算结果，不是咒语。"),
  ])}

  <h3 class="subheading">所有 TIM 实验，都逃不出这 6 步</h3>
  {code_card("TIM 实验的通用骨架（F103 标准库）", r"""
/* 1. 开时钟：TIM2/3/4 在 APB1，GPIO 在 APB2 */
RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE);
RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

/* 2. 选时钟源：大多数实验用内部时钟 */
TIM_InternalClockConfig(TIM2);

/* 3. 配时基：PSC 管“数多快”，ARR 管“数到哪” */
TIM_TimeBaseInitTypeDef tb;
tb.TIM_ClockDivision = TIM_CKD_DIV1;
tb.TIM_CounterMode   = TIM_CounterMode_Up;
tb.TIM_Period        = 100 - 1;    /* ARR：100 个数 */
tb.TIM_Prescaler     = 7200 - 1;   /* PSC：72 MHz / 7200 = 10 kHz */
tb.TIM_RepetitionCounter = 0;
TIM_TimeBaseInit(TIM2, &tb);

/* 4. 选一种“出口”：中断 / PWM / 输入捕获 / 编码器 */
TIM_ITConfig(TIM2, TIM_IT_Update, ENABLE);

/* 5. 启动，6. 在中断/主循环里处理 */
TIM_Cmd(TIM2, ENABLE);
""", tag="SPL", source="所有例程的公共骨架；第 4 步按实验替换", note="先认清这 6 步，再看每个实验只改了哪一步。")}

  <h3 class="subheading">这份笔记对应的真实工程</h3>
  {table(["实验", "定时器 / 引脚", "核心文件", "本文章节"], [
      ["6-1 定时中断", "TIM2 / 内部时钟", "<code>System/Timer.c</code>", "03"],
      ["6-2 外部时钟", "TIM2_ETR / PA0", "<code>System/Timer.c</code>", "01 扩展"],
      ["6-3 PWM 呼吸灯", "TIM2_CH1 / PA0", "<code>Hardware/PWM.c</code>", "04"],
      ["6-4 PWM 舵机", "TIM2_CH2 / PA1", "<code>Hardware/PWM.c</code>、<code>Servo.c</code>", "04"],
      ["6-5 PWM 直流电机", "TIM2_CH3 / PA2", "<code>Hardware/PWM.c</code>、<code>Motor.c</code>", "04"],
      ["6-6 输入捕获测频", "TIM3_CH1 / PA6", "<code>Hardware/IC.c</code>", "05"],
      ["6-7 PWMI 测占空比", "TIM3_CH1/CH2 / PA6", "<code>Hardware/IC.c</code>", "05"],
      ["6-8 编码器测速", "TIM3_CH1/CH2 / PA6、PA7", "<code>Hardware/Encoder.c</code>", "06"],
      ["PID 闭环", "TIM4 节拍 + TIM3 编码器 + TIM2 PWM", "<code>Control/Control.c</code>、<code>System/Timer.c</code>", "08"],
  ])}

  <div class="audience-note"><strong>推荐读法</strong><span>零基础：00 → 01 → 02 → 03，先把“数数”跑通</span><span>做过中断：01 快速复习 → 04/05/06 逐个实验</span><span>要上电机：07 迁移 → 08 闭环 → 09 验收</span></div>
</section>'''


def sec_basics():
    return f'''
<section class="content-section section-anchor" id="basics">
  {section_head("01", "COUNTER, NOT DELAY", "TIM 到底是什么？一个由时钟驱动的计数器",
                "把 TIM 想成一个会自动数数的硬件：每来一个计数脉冲，CNT 加 1；数到 ARR 就归零，并产生一次“更新事件”。中断、PWM、捕获、编码器，都是在这个过程上做文章。")}
  {goal("能画出 TIM_CLK → PSC → CNT → ARR 的链路，并解释 PSC/CNT/ARR/CCR 四个寄存器各自的作用。")}

  <article class="concept-main" style="margin-bottom:22px">
    <div class="counter-diagram" role="img" aria-label="时钟经过 PSC 分频后驱动 CNT 计数，到达 ARR 产生更新事件">
      <div class="hardware-block"><small>输入</small><strong>TIM_CLK</strong><span>72 / 84 MHz</span></div>
      <div class="hardware-arrow"><span>时钟</span>→</div>
      <div class="hardware-block orange"><small>预分频器</small><strong>PSC</strong><span>决定数多快</span></div>
      <div class="hardware-arrow">→</div>
      <div class="hardware-block teal"><small>计数器</small><strong>CNT</strong><span>0, 1, 2 …</span></div>
      <div class="hardware-arrow"><span>达到</span>→</div>
      <div class="hardware-block blue"><small>自动重装载</small><strong>ARR</strong><span>决定数到哪里</span></div>
    </div>
    <div class="update-event"><span>更新事件 Update Event</span><i></i><strong>中断 / 重装 CNT / 触发其他外设</strong></div>
  </article>

  <div class="register-grid">
    <article><span class="register-tag">PSC</span><h3>预分频寄存器</h3><p>实际分频系数是 <code>PSC + 1</code>。它先把 TIM_CLK 变成计数频率。</p><code class="formula">fCNT = fTIM / (PSC + 1)</code></article>
    <article><span class="register-tag">CNT</span><h3>当前计数值</h3><p>真正不断变化的计数器。向上计数时从 0 增到 ARR，再由更新事件回到 0。</p><code class="formula">CNT: 0 → ARR → 0</code></article>
    <article><span class="register-tag">ARR</span><h3>自动重装载值</h3><p>一个周期共有 <code>ARR + 1</code> 个计数状态，不是 ARR 个。</p><code class="formula">fUPD = fCNT / (ARR + 1)</code></article>
    <article><span class="register-tag">CCR</span><h3>捕获 / 比较寄存器</h3><p>PWM 模式下与 CNT 比较，决定有效电平持续多久；输入模式下锁存边沿时刻。</p><code class="formula">Duty ≈ CCR / (ARR + 1)</code></article>
  </div>

  {formula("f<sub>CNT</sub> = f<sub>TIM</sub> ÷ (PSC + 1)<br>f<sub>UPD</sub> = f<sub>CNT</sub> ÷ (ARR + 1)",
           "<b>PSC 和 ARR 都是“寄存器值”，硬件实际按 +1 工作。</b>这就是为什么代码里常写 <code>7200 - 1</code>、<code>100 - 1</code>：让读代码的人一眼看到“我要 7200 分频、100 个数”。")}

  <h3 class="subheading">四种用法，分别动了哪一块？</h3>
  {table(["用途", "CNT 由谁改变", "谁在看 CNT", "最终结果"], [
      ["更新中断", "内部时钟 / 外部脉冲", "ARR 比较", "到点产生中断，建立节拍"],
      ["PWM 输出", "内部时钟", "CCR 比较", "引脚输出高低电平，控制能量"],
      ["输入捕获", "内部时钟", "外部边沿触发锁存", "把“边沿时刻”存进 CCR，测频率/占空比"],
      ["编码器接口", "A/B 相边沿", "硬件根据相位加减", "CNT 直接表示位置/方向，读一次得增量"],
  ])}

  <h3 class="subheading">同一件事的三种写法：寄存器 / SPL / HAL</h3>
  {code_tabs("basics-code", [
      {"id": "basics-reg", "label": "寄存器版（理解用）", "src": r"""
/* 仅用于理解：让 TIM2 每 10 ms 产生一次更新事件 */
RCC->APB1ENR |= RCC_APB1ENR_TIM2EN;      /* 开 TIM2 时钟 */

TIM2->PSC = 7200 - 1;                    /* 72 MHz / 7200 = 10 kHz */
TIM2->ARR = 100 - 1;                     /* 10 kHz / 100 = 100 Hz = 10 ms */
TIM2->CNT = 0;
TIM2->EGR = TIM_EGR_UG;                  /* 立刻把 PSC/ARR 装入影子寄存器 */
TIM2->SR  = (uint16_t)~TIM_SR_UIF;       /* 清掉 UG 产生的更新标志 */
TIM2->DIER |= TIM_DIER_UIE;              /* 允许更新中断 */
TIM2->CR1 |= TIM_CR1_CEN;                /* 启动计数器 */

/* 还需要 NVIC_EnableIRQ(TIM2_IRQn)，完整版见第 03 节 */
""", "source": "寄存器版：看清每一位在做什么；工程里更推荐 SPL/HAL", "note": "UG 位会立刻产生一次更新事件，所以后面要清 UIF；这是初始化时最容易多进一次中断的地方。"},
      {"id": "basics-spl", "label": "F103 SPL", "src": r"""
RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE);
TIM_InternalClockConfig(TIM2);

TIM_TimeBaseInitTypeDef tb;
tb.TIM_ClockDivision = TIM_CKD_DIV1;
tb.TIM_CounterMode   = TIM_CounterMode_Up;
tb.TIM_Period        = 100 - 1;
tb.TIM_Prescaler     = 7200 - 1;
tb.TIM_RepetitionCounter = 0;
TIM_TimeBaseInit(TIM2, &tb);

TIM_ClearFlag(TIM2, TIM_FLAG_Update);
TIM_ITConfig(TIM2, TIM_IT_Update, ENABLE);
TIM_Cmd(TIM2, ENABLE);
""", "source": "与 6-1 Timer.c 的结构相同，只是把 ARR 写成 100-1 得到 10 ms", "note": "注意 TIM_Period 是寄存器值，不是“周期数”；要 100 个数就写 99。"},
      {"id": "basics-hal", "label": "F407 HAL", "src": r"""
/* CubeMX: TIM4 → Internal Clock
   Prescaler = 8400 - 1
   Counter Period = 100 - 1
   NVIC: TIM4 global interrupt = enabled */

HAL_TIM_Base_Start_IT(&htim4);

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    if (htim->Instance == TIM4) {
        /* 每 10 ms 执行一次 */
    }
}
""", "source": "F407: 84 MHz / 8400 = 10 kHz；/100 = 100 Hz", "note": "CubeMX 里填的是寄存器值，所以同样写 8400-1、100-1。"},
  ])}

  <h3 class="subheading">扩展：外部时钟模式（6-2）</h3>
  <p>如果你想让“外部脉冲”而不是内部时钟来驱动 CNT，就用外部时钟模式。此时 CNT 数的是 PA0 上的脉冲个数，更新事件可以每 10 个脉冲触发一次。</p>
  {code_card("F103：TIM2_ETR / PA0 外部时钟模式 2", r"""
RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE);
RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

GPIO_InitTypeDef gpio;
gpio.GPIO_Mode = GPIO_Mode_IPU;          /* ETR 输入，上拉 */
gpio.GPIO_Pin  = GPIO_Pin_0;
gpio.GPIO_Speed = GPIO_Speed_50MHz;
GPIO_Init(GPIOA, &gpio);

/* 外部时钟模式 2：外部脉冲直接驱动 CNT */
TIM_ETRClockMode2Config(TIM2, TIM_ExtTRGPSC_OFF,
                        TIM_ExtTRGPolarity_NonInverted, 0x00);

TIM_TimeBaseInitTypeDef tb;
tb.TIM_ClockDivision = TIM_CKD_DIV1;
tb.TIM_CounterMode   = TIM_CounterMode_Up;
tb.TIM_Period        = 10 - 1;            /* 每 10 个外部脉冲一次更新 */
tb.TIM_Prescaler     = 1 - 1;
tb.TIM_RepetitionCounter = 0;
TIM_TimeBaseInit(TIM2, &tb);

TIM_ClearFlag(TIM2, TIM_FLAG_Update);
TIM_ITConfig(TIM2, TIM_IT_Update, ENABLE);
TIM_Cmd(TIM2, ENABLE);
""", tag="SPL", source="6-2定时器外部时钟/System/Timer.c", note="此时 PSC 分的是外部脉冲，不是 72 MHz；不要把它和内部时钟的算法混用。")}

  {callout("warning", "×2", "“定时器时钟”不一定是 PCLK：先看 APB 预分频",
           "F103：APB1=36 MHz，但 TIM2/3/4 的时钟是 72 MHz；F407：APB1=42 MHz，TIM2/3/4=84 MHz。规则是：APB 预分频 ≠ 1 时，定时器时钟 = PCLK × 2。算 PSC 之前先确认这个数。")}

  {verify("用示波器/逻辑分析仪看 PA5 翻转", "在 TIM2 中断里翻转一个 GPIO，测到每 10 ms 翻转一次（方波周期 20 ms），就说明 PSC/ARR 和中断都对了。没有仪器时，用 OLED 显示计数并与手机秒表对比。")}
</section>'''


def sec_calculator():
    return f'''
<section class="content-section section-anchor" id="calculator">
  {section_head("02", "CLOCK TO PERIOD", "先算清楚，再写寄存器：PSC / ARR 反推",
                "这一节只做一件事：给定 TIM_CLK 和目标周期，算出 PSC、ARR，并解释为什么代码里要写 -1。计算器可以玩，但考试/调试时你要能自己列式。")}
  {goal("能独立完成“72 MHz → 10 ms”和“84 MHz → 20 kHz PWM”的 PSC/ARR 计算，并解释 ARR 写 100 与 99 的差别。")}

  <div class="calculator-shell">
    <div class="calculator-controls">
      <div class="calc-title"><span class="status-dot"></span><h3>TIM 参数计算器</h3><output id="calc-status">参数有效</output></div>
      <div class="preset-row" aria-label="参数预设">
        <button type="button" class="preset active" data-clock="72" data-psc="7199" data-arr="99" data-ccr="50">F103 · 10 ms</button>
        <button type="button" class="preset" data-clock="72" data-psc="7199" data-arr="9999" data-ccr="50">F103 · 1 s</button>
        <button type="button" class="preset" data-clock="72" data-psc="35" data-arr="99" data-ccr="25">F103 · PWM 20 kHz</button>
        <button type="button" class="preset" data-clock="84" data-psc="8399" data-arr="99" data-ccr="50">F407 · 10 ms</button>
        <button type="button" class="preset" data-clock="84" data-psc="41" data-arr="99" data-ccr="25">F407 · PWM 20 kHz</button>
      </div>
      <div class="input-grid">
        <label><span>定时器时钟 <small>TIM_CLK</small></span><div class="input-unit"><input id="timer-clock" type="number" min="0.001" max="500" step="0.001" value="72"><b>MHz</b></div></label>
        <label><span>预分频值 <small>PSC</small></span><div class="input-unit"><input id="timer-psc" type="number" min="0" max="65535" step="1" value="7199"><b>0–65535</b></div></label>
        <label><span>自动重装载 <small>ARR</small></span><div class="input-unit"><input id="timer-arr" type="number" min="0" max="65535" step="1" value="99"><b>0–65535</b></div></label>
        <label><span>比较值 <small>CCR · 仅 PWM</small></span><div class="input-unit"><input id="timer-ccr" type="number" min="0" max="65535" step="1" value="50"><b>0–65535</b></div></label>
      </div>
      <p class="calc-error" id="calc-error" role="alert"></p>
      <div class="formula-strip">f<sub>update</sub> = f<sub>TIM</sub> ÷ [(PSC + 1) × (ARR + 1)]</div>
    </div>
    <div class="calculator-results" aria-live="polite">
      <div class="result-primary"><span>更新频率</span><strong id="update-frequency">100 Hz</strong><small>中断 / PWM 的重复频率</small></div>
      <div class="result-secondary"><div><span>更新周期</span><strong id="update-period">10 ms</strong></div><div><span>计数频率</span><strong id="counter-frequency">10 kHz</strong></div><div><span>PWM 占空比</span><strong id="duty-value">50%</strong></div></div>
    </div>
    <div class="waveform-panel">
      <div class="waveform-head"><span>PWM1 · 高极性</span><span id="wave-duty-label">CCR = 50 · 50%</span></div>
      <svg id="pwm-scope" viewBox="0 0 800 180" role="img" aria-label="随计算器参数变化的 PWM 波形">
        <defs><pattern id="scope-grid" width="40" height="30" patternUnits="userSpaceOnUse"><path d="M40 0H0V30" fill="none" stroke="currentColor" stroke-width="1"/></pattern></defs>
        <rect width="800" height="180" fill="url(#scope-grid)" class="scope-grid"/>
        <line x1="0" y1="145" x2="800" y2="145" class="scope-axis"/>
        <path id="pwm-wave" d="M20 145V30H195V145H370V30H545V145H720" class="pwm-wave"/>
        <text x="20" y="169">0</text><text x="370" y="169">一个周期</text><text x="720" y="169">两个周期</text>
      </svg>
    </div>
  </div>

  <h3 class="subheading">把计算器翻译成代码</h3>
  {code_tabs("calc-code", [
      {"id": "calc-10ms", "label": "F103 · 10 ms", "src": r"""
/* 目标：10 ms 更新一次，TIM_CLK = 72 MHz */
/* 先选计数频率：10 kHz（每 100 µs 数一下） */
uint16_t psc = 7200 - 1;     /* 72 MHz / 7200 = 10 kHz */
uint16_t arr = 100 - 1;      /* 10 kHz / 100   = 100 Hz = 10 ms */

TIM_TimeBaseInitTypeDef tb;
tb.TIM_ClockDivision = TIM_CKD_DIV1;
tb.TIM_CounterMode   = TIM_CounterMode_Up;
tb.TIM_Period        = arr;
tb.TIM_Prescaler     = psc;
tb.TIM_RepetitionCounter = 0;
TIM_TimeBaseInit(TIM2, &tb);
""", "source": "与 6-1 相同的结构；6-1 实际写 ARR=10000，所以是 1.0001 s", "note": "先定“计数频率”，再定“数多少个”。两步都比直接套公式更不容易错。"},
      {"id": "calc-1s", "label": "F103 · 1 s", "src": r"""
/* 目标：1 s 更新一次，TIM_CLK = 72 MHz */
/* 方案：计数频率 10 kHz，数 10000 个 */
uint16_t psc = 7200 - 1;     /* 10 kHz */
uint16_t arr = 10000 - 1;    /* 10 kHz / 10000 = 1 Hz = 1 s */

/* 若写成 ARR = 10000（6-1 的原始代码），实际是 10001 个数：
   1 / (10 kHz / 10001) = 1.0001 s —— 这就是“约 1 秒”的来源 */
""", "source": "6-1定时器定时中断/System/Timer.c 的实际参数", "note": "不是“差一点无所谓”：做 RTC/采样节拍时，长期累积会体现出来。"},
      {"id": "calc-20k", "label": "F103 · 20 kHz PWM", "src": r"""
/* 目标：20 kHz PWM，TIM_CLK = 72 MHz */
/* 先定计数频率 2 MHz：72 / 36 = 2 MHz */
uint16_t psc = 36 - 1;       /* PSC = 35 */
uint16_t arr = 100 - 1;      /* 2 MHz / 100 = 20 kHz */

/* CCR 取 0..100，占空比 = CCR / 100 */
TIM_SetCompare3(TIM2, 50);   /* 约 50% */
""", "source": "6-5PWM驱动直流电机/Hardware/PWM.c", "note": "同样的 20 kHz，也可以选 1 MHz 计数 + ARR=49；频率一样，占空比分辨率不同。"},
      {"id": "calc-84", "label": "F407 · 84 MHz", "src": r"""
/* F407: TIM2/3/4 时钟 = 84 MHz（APB1=42 MHz，定时器 ×2） */
/* 10 ms: 84 MHz / 8400 = 10 kHz；/100 = 100 Hz */
htim4.Init.Prescaler = 8400 - 1;
htim4.Init.Period    = 100 - 1;

/* 20 kHz PWM: 84 MHz / 42 = 2 MHz；/100 = 20 kHz */
htim2.Init.Prescaler = 42 - 1;
htim2.Init.Period    = 100 - 1;
""", "source": "F407 HAL + CubeMX：参数含义与 F103 完全相同", "note": "换芯片只换 TIM_CLK，计算思路不变；这就是“迁移”而不是“重学”。"},
  ])}

  {formula("PSC = f<sub>TIM</sub> ÷ (f<sub>CNT</sub>) − 1<br>ARR = f<sub>CNT</sub> ÷ f<sub>UPD</sub> − 1",
           "先决定 <b>fCNT</b>（计数频率），再决定 <b>fUPD</b>（更新/PWM 频率）。两个除法都把“目标频率”放在分母，减 1 是因为寄存器从 0 开始数。")}

  {table(["目标", "TIM_CLK", "PSC", "ARR", "结果"], [
      ["10 ms 中断", "72 MHz", "<code>7199</code>", "<code>99</code>", "100 Hz，10 ms"],
      ["1 s 中断", "72 MHz", "<code>7199</code>", "<code>9999</code>", "1 Hz，1 s"],
      ["20 kHz PWM", "72 MHz", "<code>35</code>", "<code>99</code>", "2 MHz / 100"],
      ["50 Hz 舵机", "72 MHz", "<code>71</code>", "<code>19999</code>", "1 MHz / 20000"],
      ["10 ms 中断", "84 MHz", "<code>8399</code>", "<code>99</code>", "100 Hz，10 ms"],
      ["20 kHz PWM", "84 MHz", "<code>41</code>", "<code>99</code>", "2 MHz / 100"],
  ])}

  {callout("warning", "!", "ARR 写 99 还是 100？看“想要多少个数”",
           "向上计数时，CNT 从 0 数到 ARR，共 <b>ARR+1</b> 个状态。要 100 个数就写 99；写 100 就是 101 个数。PSC 同理：要 7200 分频就写 7199。代码里写 <code>7200 - 1</code> 只是把这个“减一”显式化，不是必须写成表达式。")}

  {verify("先算后测", "用计算器得到 10 ms，再把程序里的 TIM2 中断翻转 GPIO，测方波周期应为 20 ms（翻转一次 10 ms）。如果测到 20.002 ms，说明 ARR 多了一个数；如果差很多，先查 TIM_CLK 是否取错。")}
</section>'''


def sec_interrupt():
    return f'''
<section class="content-section section-anchor" id="interrupt">
  {section_head("03", "PERIODIC INTERRUPT", "定时中断：让硬件替你建立系统心跳",
                "目标不是“会写 TIM2_IRQHandler”，而是知道一次更新事件怎样从 CNT/ARR 走到 NVIC，再到你的回调；以及为什么中断里不能做慢活。")}
  {goal("能独立配置 10 ms 更新中断（SPL 和 HAL 各一遍），并用 GPIO 翻转/计数验证周期。")}

  {key_cards([
      ("01 / 事件", "更新事件 ≠ 中断", "CNT 到 ARR 一定产生更新事件；只有使能 UIE 并且 NVIC 放行，才会进中断。"),
      ("02 / 两扇门", "外设开关 + NVIC", "TIM_ITConfig 开外设中断源，NVIC_Init 开 CPU 的门；少一个都不进。"),
      ("03 / 清标志", "先清再开，进函数再清", "初始化产生的更新标志要先清；ISR 里处理完必须清，否则会反复进。"),
  ])}

  <ol class="config-flow">
    <li><span>1</span><div><strong>开 TIM 时钟</strong><p>TIM2/3/4 在 APB1；用哪个开哪个。</p></div></li>
    <li><span>2</span><div><strong>配时基</strong><p>PSC、ARR、向上计数。先算再填。</p></div></li>
    <li><span>3</span><div><strong>清更新标志</strong><p>初始化写入可能已经置位 UIF，先清掉。</p></div></li>
    <li><span>4</span><div><strong>开更新中断</strong><p><code>TIM_ITConfig(TIM2, TIM_IT_Update, ENABLE)</code>。</p></div></li>
    <li><span>5</span><div><strong>配 NVIC</strong><p>选 IRQ 通道、抢占/响应优先级，使能。</p></div></li>
    <li><span>6</span><div><strong>启动 + 处理</strong><p><code>TIM_Cmd</code>；ISR 里判断、做事、清标志。</p></div></li>
  </ol>

  {code_tabs("it-code", [
      {"id": "it-f103", "label": "F103 · Timer.c", "src": r"""
#include "stm32f10x.h"

volatile uint16_t Num = 0;          /* ISR 写、main 读：必须 volatile */

void Timer_Init(void)
{
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE);

    TIM_InternalClockConfig(TIM2);

    TIM_TimeBaseInitTypeDef tb;
    tb.TIM_ClockDivision = TIM_CKD_DIV1;
    tb.TIM_CounterMode   = TIM_CounterMode_Up;
    tb.TIM_Period        = 10000 - 1;   /* 10 kHz / 10000 = 1 Hz */
    tb.TIM_Prescaler     = 7200 - 1;    /* 72 MHz / 7200 = 10 kHz */
    tb.TIM_RepetitionCounter = 0;
    TIM_TimeBaseInit(TIM2, &tb);

    TIM_ClearFlag(TIM2, TIM_FLAG_Update);
    TIM_ITConfig(TIM2, TIM_IT_Update, ENABLE);

    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);
    NVIC_InitTypeDef nvic;
    nvic.NVIC_IRQChannel = TIM2_IRQn;
    nvic.NVIC_IRQChannelCmd = ENABLE;
    nvic.NVIC_IRQChannelPreemptionPriority = 2;
    nvic.NVIC_IRQChannelSubPriority = 1;
    NVIC_Init(&nvic);

    TIM_Cmd(TIM2, ENABLE);
}

void TIM2_IRQHandler(void)
{
    if (TIM_GetITStatus(TIM2, TIM_IT_Update) == SET)
    {
        Num++;                                  /* 只做短任务 */
        TIM_ClearITPendingBit(TIM2, TIM_IT_Update);
    }
}
""", "source": "6-1定时器定时中断/System/Timer.c（已改为 ARR=10000-1，Num 加 volatile）", "note": "函数名必须是 TIM2_IRQHandler，和启动文件向量表一致；写在 Timer.c 或 stm32f10x_it.c 都可以。"},
      {"id": "it-main", "label": "F103 · main.c", "src": r"""
#include "stm32f10x.h"
#include "OLED.h"
#include "Timer.h"

extern volatile uint16_t Num;

int main(void)
{
    OLED_Init();
    Timer_Init();

    OLED_ShowString(1, 1, "Num:");
    while (1)
    {
        OLED_ShowNum(1, 5, Num, 5);   /* 主循环只负责显示，不参与计时 */
    }
}
""", "source": "6-1定时器定时中断/User/main.c", "note": "如果你用 OLED_ShowNum(Num) 发现数字不动，先查 Num 是否 volatile、编译器优化等级是否把它缓存了。"},
      {"id": "it-f407", "label": "F407 · HAL", "src": r"""
/* CubeMX: TIM4 → Internal Clock
   Prescaler       = 8400 - 1
   Counter Period  = 100 - 1
   NVIC Settings   → TIM4 global interrupt = enabled */

/* USER CODE BEGIN 2 */
HAL_TIM_Base_Start_IT(&htim4);

/* USER CODE BEGIN 4 */
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    if (htim->Instance == TIM4)
    {
        /* 每 10 ms 执行一次：只做短任务 */
    }
}
""", "source": "F407 HAL：CubeMX 生成 htim4，用户只负责 Start 和回调", "note": "HAL 已经在 IRQHandler 里清标志；你的回调里不要再清，也不要判断 TIM_FLAG_Update。"},
  ])}

  <h3 class="subheading">逐行看：这几行分别在做什么</h3>
  {table(["代码", "作用", "不写会怎样"], [
      ["<code>RCC_APB1PeriphClockCmd(...TIM2, ENABLE)</code>", "给 TIM2 供电/时钟", "寄存器写不进去，完全不动"],
      ["<code>TIM_InternalClockConfig(TIM2)</code>", "选择内部时钟源", "可能沿用外部/编码器模式，计数频率不对"],
      ["<code>TIM_Period = 10000 - 1</code>", "ARR：数 10000 个数", "写成 10000 会多一个数（1.0001 s）"],
      ["<code>TIM_ClearFlag(...Update)</code>", "清初始化产生的 UIF", "刚开中断就立刻误进一次"],
      ["<code>TIM_ITConfig(...Update, ENABLE)</code>", "允许更新事件请求中断", "CNT 照常数，但 CPU 收不到"],
      ["<code>NVIC_Init(...)</code>", "让 NVIC 把 TIM2 中断送给 CPU", "外设标志置位，但 CPU 不响应"],
      ["<code>TIM_Cmd(TIM2, ENABLE)</code>", "启动 CNT", "配置全对，但计数器不走"],
  ])}

  {callout("danger", "!", "你 6-1 的 Num 没有 volatile",
           "中断里 <code>Num++</code>，主循环里读 <code>Num</code>。在 -O0 下可能正常，但开优化后编译器可能把 Num 缓存到寄存器，OLED 永远显示旧值。改成 <code>volatile uint16_t Num</code>，并在 Timer.c 用 <code>extern volatile uint16_t Num;</code> 声明。volatile 只保证“每次真读内存”，不保证原子性；16 位读写在本例足够简单，复杂共享数据仍要临界区。")}

  {code_card("验证：在中断里翻转 PA5，用示波器看 10 ms", r"""
void TIM2_IRQHandler(void)
{
    if (TIM_GetITStatus(TIM2, TIM_IT_Update) == SET)
    {
        GPIO_WriteBit(GPIOA, GPIO_Pin_5,
                      (BitAction)(1 - GPIO_ReadOutputDataBit(GPIOA, GPIO_Pin_5)));
        TIM_ClearITPendingBit(TIM2, TIM_IT_Update);
    }
}
/* PA5 方波周期应为 20 ms（高低各 10 ms） */
""", tag="验证", source="只在调试时用；正式代码不要把业务塞进 ISR", note="用示波器/逻辑分析仪量周期，比用 OLED 肉眼估更可靠。")}

  {callout("warning", "×", "中断里不要做这些", "HAL_Delay/软件延时、刷 OLED、printf、等串口、浮点大运算、长 memcpy。它们会让中断执行时间超过 10 ms，系统节拍就崩了。把数据放进 volatile 标志/环形缓冲，主循环再处理。")}

  {verify("三个必须通过的检查", "① 不接调试器，OLED 计数每秒加 1；② 在 ISR 翻转 GPIO，周期 20 ms；③ 把 ARR 改成 9999，计数应变成约 1.0001 s 一次——能预测并解释变化，才算真的会了。")}
</section>'''


def sec_pwm():
    return f'''
<section class="content-section section-anchor" id="pwm">
  {section_head("04", "OUTPUT COMPARE / PWM", "PWM：ARR 管频率，CCR 管占空比",
                "PWM 不是“输出模拟电压”，而是用固定周期的高低电平，让负载得到的平均能量可变。时基仍然由 PSC/ARR 决定；CCR 只改变高电平在周期里的宽度。")}
  {goal("能针对 LED、舵机、直流电机三种负载，分别算出 PSC/ARR，并用 CCR 控制亮度/角度/转速。")}

  {key_cards([
      ("01 / 频率", "PSC + ARR 决定", "fPWM = fTIM / [(PSC+1)(ARR+1)]。改频率要同时看这两个数。"),
      ("02 / 占空比", "CCR 决定", "PWM1 + 高极性：CNT < CCR 输出高。CCR=0 全低，CCR≥ARR+1 全高。"),
      ("03 / 分辨率", "ARR+1 决定", "ARR=99 只有 100 档（约 1%）；要更细就增大 ARR，但频率会下降。"),
  ])}

  <div class="pwm-principle">
    <div class="pwm-chart" role="img" aria-label="CNT 从 0 计到 ARR，低于 CCR 时 PWM 输出高电平">
      <svg viewBox="0 0 700 240">
        <defs><pattern id="pwm-grid" width="35" height="30" patternUnits="userSpaceOnUse"><path d="M35 0H0V30" fill="none" stroke="currentColor"/></pattern></defs>
        <rect width="700" height="240" fill="url(#pwm-grid)" class="chart-grid"/>
        <path d="M35 180L330 45L625 180" class="cnt-line"/>
        <line x1="35" y1="102" x2="625" y2="102" class="ccr-line"/>
        <path d="M35 211V130H200V211H365V130H530V211H625" class="output-line"/>
        <text x="310" y="34">ARR = 99</text><text x="638" y="106">CCR = 50</text><text x="22" y="202">0</text><text x="255" y="233">CNT</text>
      </svg>
    </div>
    <div class="pwm-equations">
      <div><span>频率</span><strong>20 kHz</strong><code>72 MHz / 36 / 100</code></div>
      <div><span>占空比</span><strong>CCR %</strong><code>ARR = 99 时，0…100 个计数</code></div>
      <div><span>分辨率</span><strong>1%</strong><code>每改变 CCR 1，占空比约变 1%</code></div>
    </div>
  </div>

  {formula("f<sub>PWM</sub> = f<sub>TIM</sub> ÷ [(PSC+1)(ARR+1)]<br>Duty = CCR ÷ (ARR+1)",
           "同一个 <b>ARR</b> 下，CCR 越大，高电平越宽；CCR 超过 ARR+1 后一直是 100%。PWM 模式 1 + 高极性是最常用的组合。")}

  <h3 class="subheading">三个真实场景，不要一套参数打天下</h3>
  {table(["负载", "目标", "PSC", "ARR", "CCR 范围", "为什么"], [
      ["LED 呼吸灯", "1 kHz", "<code>720-1</code>", "<code>100-1</code>", "0…100", "人眼看不到 1 kHz 闪烁，100 档够用"],
      ["舵机 SG90", "50 Hz / 20 ms", "<code>72-1</code>", "<code>20000-1</code>", "500…2500", "脉宽 0.5–2.5 ms 对应角度"],
      ["直流电机", "20 kHz", "<code>36-1</code>", "<code>100-1</code>", "0…100", "高于可闻频率，减少啸叫；100 档够调速"],
  ])}
  <p class="table-note">表里的 PSC/ARR 是寄存器值；<code>72-1</code> 表示“7200 分频”。LED 和电机都用 100 档，但频率不同；舵机必须 50 Hz，不能直接套 LED 的 1 kHz。</p>

  {code_tabs("pwm-code", [
      {"id": "pwm-f103-init", "label": "F103 · PWM 初始化", "src": r"""
void PWM_Init(void)
{
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE);
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

    GPIO_InitTypeDef gpio;
    gpio.GPIO_Mode = GPIO_Mode_AF_PP;   /* 引脚交给 TIM2 */
    gpio.GPIO_Pin  = GPIO_Pin_0;        /* PA0 = TIM2_CH1 */
    gpio.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &gpio);

    TIM_InternalClockConfig(TIM2);

    TIM_TimeBaseInitTypeDef tb;
    tb.TIM_ClockDivision = TIM_CKD_DIV1;
    tb.TIM_CounterMode   = TIM_CounterMode_Up;
    tb.TIM_Period        = 100 - 1;     /* ARR */
    tb.TIM_Prescaler     = 720 - 1;     /* 72 MHz / 720 = 100 kHz */
    tb.TIM_RepetitionCounter = 0;
    TIM_TimeBaseInit(TIM2, &tb);

    TIM_OCInitTypeDef oc;
    TIM_OCStructInit(&oc);
    oc.TIM_OCMode      = TIM_OCMode_PWM1;
    oc.TIM_OCPolarity  = TIM_OCPolarity_High;
    oc.TIM_OutputState = TIM_OutputState_Enable;
    oc.TIM_Pulse       = 0;             /* 上电先 0% */
    TIM_OC1Init(TIM2, &oc);

    TIM_Cmd(TIM2, ENABLE);
}

void PWM_SetCompare1(uint16_t compare)
{
    TIM_SetCompare1(TIM2, compare);     /* 运行时只改 CCR */
}
""", "source": "6-3 PWM驱动LED呼吸灯/Hardware/PWM.c（1 kHz）", "note": "PSC=719 时计数频率 100 kHz，ARR=99 时 PWM 1 kHz；CCR 0…100 对应 0…100%。"},
      {"id": "pwm-f103-main", "label": "F103 · 呼吸灯", "src": r"""
int main(void)
{
    OLED_Init();
    PWM_Init();

    while (1)
    {
        for (uint8_t i = 0; i <= 100; i++)
        {
            PWM_SetCompare1(i);      /* 变亮 */
            Delay_ms(10);
        }
        for (uint8_t i = 0; i <= 100; i++)
        {
            PWM_SetCompare1(100 - i);/* 变暗 */
            Delay_ms(10);
        }
    }
}
""", "source": "6-3 PWM驱动LED呼吸灯/User/main.c", "note": "亮度变化速度由 Delay 决定；PWM 频率不变，只改 CCR。"},
      {"id": "pwm-f103-servo", "label": "F103 · 舵机", "src": r"""
/* 舵机要 50 Hz：72 MHz / 72 = 1 MHz，1 个数 = 1 µs */
/* ARR = 20000 - 1 → 20000 µs = 20 ms */
void Servo_Init(void)
{
    PWM_Init();      /* 内部使用 TIM2_CH2 / PA1，PSC=71, ARR=19999 */
}

void Servo_SetAngle(float angle)
{
    /* 0.5 ms…2.5 ms → CCR 500…2500 */
    uint16_t ccr = (uint16_t)(500 + angle / 180.0f * 2000.0f);
    PWM_SetCompare2(ccr);
}
""", "source": "6-4PWM驱动舵机/Hardware/Servo.c（实际使用 PA1 / TIM2_CH2）", "note": "舵机电源要独立 5–6 V，和单片机共地；不要用 3.3V 引脚直接给舵机供电。"},
      {"id": "pwm-f103-motor", "label": "F103 · 直流电机", "src": r"""
/* TIM2_CH3 / PA2：20 kHz，CCR 0…100 */
void Motor_SetSpeed(int8_t speed)
{
    if (speed > 0) {
        GPIO_SetBits(GPIOA, GPIO_Pin_4);     /* 方向 1 */
        GPIO_ResetBits(GPIOA, GPIO_Pin_5);
        PWM_SetCompare3(speed);
    } else {
        GPIO_SetBits(GPIOA, GPIO_Pin_5);     /* 方向 2 */
        GPIO_ResetBits(GPIOA, GPIO_Pin_4);
        PWM_SetCompare3(-speed);
    }
}
""", "source": "6-5PWM驱动直流电机/Hardware/Motor.c", "note": "PWM 只给驱动器逻辑输入，电机电源由驱动器提供；上电先 CCR=0，轮子架空。"},
      {"id": "pwm-f407", "label": "F407 · HAL", "src": r"""
/* CubeMX: TIM2 CH3 → PWM Generation CH3, PA2
   Prescaler = 42 - 1
   Counter Period = 100 - 1
   PWM Mode 1, Pulse = 0, CH Polarity = High */

HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_3);
__HAL_TIM_SET_COMPARE(&htim2, TIM_CHANNEL_3, 50);  /* 50% */

/* 舵机：Prescaler=84-1, Period=20000-1, CCR=500…2500 */
/* LED：  Prescaler=840-1, Period=100-1, CCR=0…100 */
""", "source": "F407: 84 MHz / 42 = 2 MHz；/100 = 20 kHz", "note": "换频率只改 PSC/ARR；换占空比只改 CCR。CubeMX 里的 Pulse 就是 CCR 初值。"},
  ])}

  {callout("danger", "!", "PWM 引脚不能直接驱动电机/舵机", "PA2 输出的是 3.3V 逻辑信号，电流很小。电机必须经过驱动模块（如 TB6612/L298N），舵机电源单独供 5–6V 并与单片机共地。否则不是“转不动”，而是可能烧引脚。")}

  {callout("warning", "⚠", "你 6-4 的注释和实际引脚有出入", "6-4 的 <code>PWM.c</code> 实际把 PA1 配成 <code>TIM2_CH2</code>，时基是 PSC=72-1、ARR=20000-1；但注释里还留着“PA0 / 通道 2”的旧描述。以代码和原理图为准，不要照抄注释。")}

  {verify("先看波形，再接负载", "用示波器/逻辑分析仪测 PA0/PA1/PA2：频率应为 1 kHz / 50 Hz / 20 kHz，占空比随 CCR 变化。没有仪器时，先接 LED 看亮度，再接舵机/电机；舵机第一次测试把角度设 90°，并准备随时断电。")}
</section>'''
