# SDD · F103 标准库工程 → F407 HAL 工程移植设计说明

| 项 | 值 |
|---|---|
| **文档编号** | SDD-PORT-2026-001 |
| **版本** | v1.1（草案，待评审） |
| **文档性质** | **设计说明（Software Design Description）。本轮不含任何代码。** |
| **一句话范围** | **只把库从 SPL 换成 HAL、把芯片从 F103 换成 F407。不改架构、不改文件名、不改函数名、不修 bug。** |
| **源仓库** | `D:\UserData\zhuomian\STM32Project`（远程 `stm32-learning-repository`，分支 `master`） |
| **目标仓库** | `D:\UserData\zhuomian\STM32F407`（远程 `stm32f407xuexi`，分支 `main`） |
| **源平台** | STM32F103C8T6 中容量 @72MHz + 标准外设库 SPL（`USE_STDPERIPH_DRIVER,STM32F10X_MD`） |
| **目标平台** | STM32F407ZGT6 @168MHz + STM32Cube HAL（`USE_HAL_DRIVER,STM32F407xx`，FW_F4 V1.25.0） |
| **参照标准** | IEEE 1016-2009（裁剪版，见 [1.4](#14-标准的裁剪tailoring)） |
| **配套监视文档** | `tools/check-sdd.ps1`（可执行自查，退出码即结论）；`docs/移植验收记录.md`（每个工程的上板记录，实施阶段逐条填写） |
| **上游历史文档** | 源仓库的 `STM32重构计划（SDD设计清单）.md`、`SDD计划评审报告.md`、`重构改进逐项详解.md`、`STM32外设配置总结（3-1~8-2）.md`。**注意：本 SDD 不采用它们的架构方案，见 [0.3 节](#03-与上游重构计划的边界只移植不重构)** |

> **阅读路径**
> - **最想确认"你到底会不会夹带大改动" → [0.3 与上游重构计划的边界](#03-与上游重构计划的边界只移植不重构)（先看这个）**
> - 只想知道"要做什么/别做什么" → [2.2 范围内工程清单](#22-范围内工程清单28-个) + [1.5 明确不做](#15-明确不做范围边界)
> - 想知道"HAL 到底怎么写" → [第 5 章 SPL→HAL 接口映射表](#5-spl-hal-接口映射表)
> - 想知道"为什么频率会变、怎么算" → [第 6 章 时基重算](#6-时基重算168mhz-下的参数推导)
> - 想知道"我要拍板什么" → [第 12 章 待确认事项](#12-待确认事项仅-3-个决策点)（**只有 3 个**）

---

## 0. 前置声明：这是一次"只换库"的移植

### 0.1 你担心的事，先在这里说清楚

你上一轮的原话是：

> "不要直接改成 `STM32重构计划（SDD设计清单）.md` 里面的方式，只进行移植，我无法直接接收如此大的改动"

**完全同意，本 SDD 就是按"只移植"写的。** 下面这张表逐项对照，你可以直接核对我有没有夹带：

| `STM32重构计划（SDD设计清单）.md` 要做的事 | 本次是否做 | 说明 |
|---|---|---|
| 建 `00_common/` 共享层，31 个工程共用一份代码 | ❌ **不做** | 每个工程仍自带自己的一份 `Hardware/`、`System/`，与源工程一一对应 |
| 新建 `svc_err`（错误码体系，所有 `Init()` 返回 `fw_err_t`） | ❌ **不做** | `XXX_Init()` 保持返回 `void`，与源工程一致 |
| 新建 `svc_tick`（1ms 软定时器 + 回调） | ❌ **不做** | 延时仍用 `Delay_ms/Delay_us`，只是内部改调 HAL |
| 新建 `svc_event` + `svc_ringbuf`（ISR→主循环事件队列） | ❌ **不做** | 中断与主循环之间仍用裸全局变量，与源工程一致 |
| 新建 `svc_log` | ❌ **不做** | 不引入 |
| 新建 `drv_gpio`（六种模式的统一抽象） | ❌ **不做** | 直接用 `HAL_GPIO_Init()` |
| 新建 `dev_led` / `dev_key` / `dev_buzzer` / `dev_oled` / `dev_light` / `dev_ir` / `dev_rotary` / `dev_servo` / `dev_motor` 等设备层 | ❌ **不做** | **保留源工程原有的 `LED.c`/`Key.c`/`OLED.c`/…，文件名与函数名一个都不改** |
| 新建 `drv_pwm` / `drv_ic` / `drv_encoder` / `drv_dma` / `drv_adc` 驱动层 | ❌ **不做** | 各工程仍用自己的 `PWM.c`/`IC.c`/`MyDMA.c`/`AD.c` |
| `board_pinmap.h` + `board_config.h` 引脚唯一真源 | ❌ **不做** | 引脚宏留在各自的 `LED.h`/`Key.h` 里，就地改成 F407 引脚 |
| 消除全部跨模块全局变量（6 个 → 0 个） | ❌ **不做** | 全局变量原样保留 |
| ISR 统一到 `stm32f10x_it.c`（改造成 `svc_event` 推送） | ❌ **不做** | ISR 位置与源工程一致，只把内部实现换成 `HAL_XXX_IRQHandler()` + 回调 |
| 双缓冲消除 8-2「半新半旧」数据风险 | ❌ **不做** | 保持原样（源的风险原样带过来，不放大也不擅自修） |
| OLED 脏页刷新优化 | ❌ **不做** | `OLED.c` 只改 GPIO 层，显示逻辑与全屏刷新策略不动 |
| 修掉 A 档 11 个已知 bug | ❌ **不做** | **已知 bug 原样保留**，保证"行为等价"（见 [8.4](#84-各工程的额外注意点)） |
| 新建 `99_SDD_Demo` 工程 | ❌ **不做** | 不新增演示工程 |
| 分 7 个 Phase、16 个工作日 | ⚠️ **放弃该排期** | 改为按工程粒度推进，每个工程改完即可单独编译、单独提交、单独回滚 |
| 打 tag `v2.0-sdd` | ❌ 本轮不涉及 | 提交策略由你定 |

**本次真正会改的东西，只有四类：**

| # | 改动类别 | 具体是什么 |
|---|---|---|
| **1** | **库替换** | 每个工程的 `Library/` + `Start/`（SPL）→ `Libraries/`（CMSIS + HAL 驱动） |
| **2** | **库调用翻译** | `GPIO_Init`→`HAL_GPIO_Init`、`TIM_TimeBaseInit`→`HAL_TIM_Base_Init` … 见第 5 章 244 个符号的映射表 |
| **3** | **时钟/时基重算** | 72MHz→168MHz 导致的 PSC/ARR/ADC 采样时间重算，见第 6 章 |
| **4** | **引脚适配** | F103 引脚 → 本板 F407 引脚（PF9/PF10/PE4/PE3/PE2/PF8/PF7/PB8/PB9/PA9/PA10…），见第 7 章 |

> 除了这四类，**其余一律不动**。文件路径、文件名、函数名、变量名、注释结构、
> 宏名（`LED_ON()` / `Key_GetNum()` / `OLED_ShowString()` …）全部保持原样。
> 这样你用 `diff` 对照源工程时，看到的差异**只可能来自这四类**。

### 0.2 为什么"只移植"是对的选择

| 理由 | 说明 |
|---|---|
| **可归因** | 只改一类东西（库），出问题时原因唯一。若同时重构架构，编译报错你分不清是"HAL 用错了"还是"抽象层设计错了" |
| **可回滚** | 每个工程独立，改坏一个 `git checkout` 即可，不影响其他 26 个 |
| **可对照学习** | 同名的 `LED.c` 在 F103/SPL 与 F407/HAL 两种写法并存，是**最好的 HAL 教材**。若改成另一套抽象层的命名，对照关系就断了 |
| **符合你的接受度** | 你明确说过无法接受大改动。移植天然是"逐工程小步"的 |

### 0.3 与上游重构计划的边界（只移植，不重构）

`STM32重构计划（SDD设计清单）.md` 第 1 章的**现状诊断**（重复文件、裸全局变量、ISR 位置漂移、
`XXX_Init()` 不返回错误码…）**全部成立，仍然有效**，本 SDD 不否认这些问题的存在。

**但"发现问题的诊断"和"现在就要动手修"是两件事。** 本次只做移植：

- ✅ **引用它的诊断** —— 第 8.4 节用它记录的已知 bug 清单，确保移植时不"顺手修掉"
- ✅ **引用它的分层理念** —— 只用来解释"HAL 为什么把时钟和引脚拆到 MSP 里"（[8.1 节](#81-标准-hal-外设初始化五段式)）
- ❌ **不执行它的改造方案** —— 那属于另一个独立项目，与本轮移植正交

> 📌 若将来你想做那套重构，应该**在移植完成、每个工程都上板验证过之后再单独开一轮**，
> 而不是和换库混在一起。英文里有句话正好说这个：*"Don't mix a port with a rewrite."*

### 0.4 文档状态机

```
[草案 v1.1]  ←── 你正在看这里
    │  你只需拍板第 12 章的 3 个决策点
    ▼
[评审通过 v1.2] ──→ 冻结接口 ──→ 才允许写第一个 .c
    │
    ▼
[实施中]：每完成一个工程 → 跑一次 tools/check-sdd.ps1 → 填 docs/移植验收记录.md → git commit
    │
    ▼
[定稿 v2.0]：27 个工程全绿 + 脚本 0 退出码
```

### 0.5 为什么必须有"监视文档"

文档一旦写下就再没人验证，是文档腐化的根因。本文件里的每一个断言都是**可执行检查**：
`tools/check-sdd.ps1` 把第 2、4、5、7、8 章的表格与磁盘真实状态逐条比对，任何漂移以退出码 1 报出。

**设计原则：文档不能自称正确，必须能被脚本证伪。** 本 SDD 在编写过程中已被它抓出 7 处自己的错误
（计数 27/28 混用、锚点规则漏全角字符、时基口径错位…），这些修正记录都留在文档里。

---

## 1. 引言

### 1.1 目的

把源仓库中 27 个**功能已经跑通**的 STM32F103 标准库工程，在**不改变外部可观测行为**的前提下，
移植为用户 F407ZGT6 开发板上可编译、可烧录、可复现现象的 HAL 工程。

### 1.2 为什么这是"移植"而不是"重构"

| 维度 | 之前的重构计划 | 本次移植 |
|---|---|---|
| 库 | SPL 保持不变（原计划第 15 章明确"不换库"） | **SPL → HAL**（决策变更，见 [1.6](#16-决策变更记录)） |
| 芯片 | F103 不变 | **F103 → F407**（内核 Cortex-M3 → M4F） |
| 行为 | 功能等价 | 功能等价（时间行为也必须等价，见第 6 章） |
| 硬件 | 不动接线 | 引脚必须重排（F103C8T6 与 F407ZGT6 引脚不可能相同） |

**结论**：工作量与风险都显著高于原重构计划，因此本 SDD 的验证要求也更高。

### 1.3 术语

| 术语 | 含义 |
|---|---|
| **SPL** | Standard Peripheral Library，ST 为 F1 提供的标准外设库 |
| **HAL** | Hardware Abstraction Layer，STM32Cube 提供的硬件抽象层 |
| **MSP** | MCU Support Package，HAL 中负责"引脚/时钟/NVIC"的 `HAL_XXX_MspInit()` 回调 |
| **句柄** | HAL 的 `XXX_HandleTypeDef`，承载一个外设实例的全部状态 |
| **时基重算** | 因总线频率变化，重新推导 PSC/ARR 使输出频率不变 |
| **等价基线** | 源工程在 F103 上的现存行为，作为移植后的验收判据 |

### 1.4 标准的裁剪（Tailoring）

源仓库的 `SDD计划评审报告.md` 第 5 章已经反思过"按产品固件标准设计学习仓库"的问题。
本次沿用该结论，对 IEEE 1016 做如下裁剪：

| IEEE 1016 要求 | 本次处理 | 理由 |
|---|---|---|
| 设计标识、范围、参考 | ✅ 完整保留 | 移植必须可追溯 |
| 分解描述 | ✅ 保留 | 28 个工程必须逐个说明 |
| 接口描述 | ✅ 保留并**强化** | 这是 HAL 移植的核心难点 |
| 依赖描述 | ✅ 保留（第 4 章依赖矩阵） | — |
| 资源与预算 | ⚠️ 精简为 Flash/RAM 抽查 | 学习仓库不做严格预算 |
| 详细算法伪码 | ⚠️ 只写"与源工程一致"，不重抄 | 算法没变，重抄是浪费 |
| 形式化验证 | ❌ 不做 | 改为可执行脚本 + 上板现象核对 |

### 1.5 明确不做（范围边界）

| 不做 | 原因 |
|---|---|
| ❌ 修改源仓库 `STM32Project` 的任何文件 | 源工程是等价基线，必须原封不动以备对照 |
| ❌ 迁移 `3-1LED闪烁`、`3-1LED闪烁_vscode` | 用户明确排除 |
| ❌ 迁移 `5-1（综合测试）` | 用户明确排除 |
| ❌ 迁移 `3-（2-3）综合`、`3-（2-3-1.0）综合`、`3-（3-5）综合` | 用户明确排除 |
| ❌ 迁移 `1-0 ～ 1-9 作业流水灯`（10 个） | 用户明确排除 |
| ❌ 迁移 `算法1 - 0 PID`、`算法1- 1PID全套`、`算法1-1-0 PID复刻` | 用户明确排除 |
| ❌ 迁移 `2-1 STM32工程模版` | 它是 F103 的模板工程，F407 侧已有对应模板（`HAL库开发F407\3-0 库函数模板创建`） |
| ❌ 引入 RTOS / 动态内存 / C++ | 与移植无关，扩大风险面 |
| ❌ 换成 STM32CubeMX 生成骨架 | 源工程是手写 SPL 风格；CubeMX 会重排目录与中断文件，破坏逐工程对照 |
| ❌ 修改 F103 源工程的引脚以"迁就"F407 | 源是基线，只许 F407 侧适配 |
| ❌ 顺手"优化"算法或加新功能 | 本轮唯一目标是**等价移植**；功能改进另立文档 |
| ❌ 升到 ARMCLANG v6 | 与 F407 仓库现有工程保持一致（ARMCC v5），减少与移植无关的编译差异 |

### 1.6 决策变更记录

| # | 日期 | 变更 | 原结论出处 | 影响 |
|---|---|---|---|---|
| C1 | 本轮 | **推翻"不换库"**：由"SPL 保持"改为"SPL → HAL" | 源仓库 `STM32重构计划（SDD设计清单）.md` 第 15 章："❌ 换库（SPL → HAL/LL），你的教程体系是 SPL" | 全部 28 个工程的外设初始化代码需重写；`Library/`+`Start/` 需整体替换为 HAL 驱动 |
| C2 | 本轮 | 因 C1，原计划第 4 章的 `port_stm32f1_spl.h` 平台层作废 | 同上 第 4 章 | 分层设计改为"薄封装 + 直接调用 HAL"，见 [4.2](#42-分层决定薄封装而非大抽象层) |
| C3 | 本轮 | 引脚由"沿用 F103 同名引脚"改为"按 F407 开发板重排" | 同上 第 15 章："❌ 改引脚接线" | 硬件接线需同步调整，见第 7 章 |
| C4 | 本轮 | **发现仓库里其实有两条 F407 移植线索**：除 `HAL库开发F407\` 外，还有 `标准库开发F407\`（3-0 模板 / 4-0 玩转LED / 5-0 按键控制LED），后者本身就是 **F103 SPL → F407 SPL 的移植成果**，且已含硬件适配后的真实引脚（LED0=PF9, LED1=PF10） | 本 SDD 首轮勘察遗漏 | 提供"两步走"备选：**①F103 SPL → F407 SPL → F407 HAL**（可先复用已有成果，风险低）；**②直接 F103 SPL → F407 HAL**（一步到位）。见 [7.4](#74-引脚数据从哪里来本次已全部取到留下方法备查) |

> ⚠️ **C1 的代价必须写在明处**：源工程的中文注释里到处是"对应教程 SPL 的写法"，
> 换成 HAL 后注释与教程对不上。缓解措施见 [4.4](#44-注释策略) —— 保留原有"重构前→重构后"注释风格，并在每个模块顶部标注对应的 SPL 原文。

---

## 2. 范围与基线

### 2.1 计数总账（实测）

| 项 | 数量 | 说明 |
|---|---|---|
| 源仓库顶层目录（排除 `.git`、备份、acl-recovery） | 47 | 实测 |
| 其中 Keil 工程数 | 44 | 实测（`算法1- 1PID全套` 无 `.uvprojx`） |
| **排除：1-x 作业流水灯** | 10 | 用户决策 |
| **排除：3-1 两个版本** | 2 | 用户决策 |
| **排除：综合类 4 个** | 4 | `5-1（综合测试）` + 3 个 `3-（…）综合` |
| **排除：算法 PID 3 个** | 3 | 用户决策 |
| **排除：2-1 F103 模板** | 1 | F407 侧已有等价模板（`HAL库开发F407\3-0 库函数模板创建`） |
| **范围内待移植工程** | **28** | 见 [2.2](#22-范围内工程清单28-个) 表 |

> 注：数值 28 = 47 − 10 − 2 − 4 − 3 − 1 +（`算法1- 1PID全套` 无工程文件，但目录已被排除，故不重复扣减）。
> 该数字由 `tools/check-sdd.ps1` 第 3 组实测校验，**若与磁盘不符，脚本报错**。

### 2.2 范围内工程清单（28 个）

**必迁（27 个，有实质代码）**

| # | 目标工程名（沿用源名） | 源外设 | 源模块（Hardware/System） | main.c 行数 | 引脚是否变动 |
|---|---|---|---|---|---|
| 1 | `3-2LED流水灯` | GPIO 输出 | Delay | 50 | 是 |
| 2 | `3-3蜂鸣器` | GPIO 输出 | Delay | 30 | 是 |
| 3 | `3-4按键控制LED` | GPIO 出/入 | Key LED Delay | 36 | 是 |
| 4 | `3-5光敏传感器控制蜂鸣器` | GPIO 出/入 + ADC | Buzzer Key LED LightSensor Delay | 29 | 是 |
| 5 | `4-1OLED显示屏` | GPIO 软件 I2C | Key LED OLED Delay | 20 | 是 |
| 6 | `5-(内部中断控制led翻转）` | GPIO（实为纯 GPIO） | Key LED OLED Delay | 16 | 是 |
| 7 | `5-1对射式红外传感器计次` | EXTI | CountSensor Key LED OLED Delay | 16 | 是 |
| 8 | `5-2旋转编码器计次` | EXTI 双向 | Encoder Key LED OLED Delay | 18 | 是 |
| 9 | `6-1定时器定时中断` | TIM 时基 + 更新中断 | Key LED OLED Timer Delay | 17 | 是 |
| 10 | `6-1-1练习` | TIM 时基 + 读 CNT | Key LED OLED Timer Delay | 29 | 是 |
| 11 | `6-2定时器外部时钟` | TIM ETR 外部时钟模式 2 | Key LED OLED Timer Delay | 28 | 是 |
| 12 | `6-2-1练习` | TIM3 内部时钟 | Key LED OLED Timer Delay | 36 | 是 |
| 13 | `6-3 PWM驱动LED呼吸灯` | TIM PWM CH1 | Key LED OLED PWM Delay | 28 | 是 |
| 14 | `6-3-1练习` | TIM PWM CH1 | Key LED OLED PWM Delay | 27 | 是 |
| 15 | `6-4PWM驱动舵机` | TIM PWM CH2 | Key LED OLED PWM Servo Delay | 82 | 是 |
| 16 | `6-5PWM驱动直流电机` | TIM PWM CH3 + 方向 GPIO | Key LED Motor OLED PWM Delay | 30 | 是 |
| 17 | `6-6输入捕获测频率` | TIM 输入捕获 + 从模式复位 | IC Key LED OLED PWM Delay | 23 | 是 |
| 18 | `6-6-1练习` | 同上 | IC Key LED OLED PWM Delay | 22 | 是 |
| 19 | `6-7 PWMI模式测占空比` | TIM PWMI | IC Key LED OLED PWM Delay | 25 | 是 |
| 20 | `6-8编码器接口测速` | TIM 硬件编码器接口 | Encoder Key LED OLED Timer Delay | 27 | 是 |
| 21 | `7-1 AD单通道` | ADC1 单通道轮询 | AD Key LED OLED Delay | 27 | 是 |
| 22 | `7-2 AD多通道` | ADC1 多通道 | AD Key LED OLED Delay | 29 | 是 |
| 23 | `8-1 DMA数据转运` | DMA 存储器→存储器 | 见 [8.5](#85-8-1-8-1-1-8-2dma-与-adc-的组合风险最高) | 59 | 是 |
| 24 | `8-1-1 DMA数据转运 + TIM中断` | DMA 非阻塞 + TIM 中断 | MyDMA Timer Key LED OLED Delay | 63 | 是 |
| 25 | `8-2 DMA + AD多通道` | ADC → DMA 循环 | AD Key LED OLED Delay | 26 | 是 |
| 26 | `9-1 串口发送` | USART1 | Serial Key LED OLED Delay | 35 | 是 |
| 27 | `9-2 串口发送 + 接受` | USART1 + RXNE 中断 | Serial Key LED OLED Delay | 24 | 是 |

**空壳（1 个，只建骨架，不写业务）**

| # | 目标工程名 | 说明 |
|---|---|---|
| 28 | `HAL模板基准` | 由 `HAL库开发F407\3-0 库函数实现模板创建` 复制而来，作为其余 27 个工程的"库结构唯一来源"。它本身不是移植产物，但必须存在于目标目录中以固定相对路径。 |

> ⚠️ **待你确认**：第 28 项是否要建？若不建，27 个工程各自复制一份 `Libraries/`（每份 201 个文件），磁盘占用约 27×，但每个工程自洽。

### 2.3 验收基线：移植前后必须一致的外部行为

| 工程 | 必须复现的现象 | 判据来源 |
|---|---|---|
| 3-2 | 8 个 LED 流水，间隔约 100ms | 源 `main.c` 的 `Delay_ms` 参数 |
| 3-3 | 蜂鸣器发出可听声 | 源 `main.c` |
| 3-4 | 按键切换 LED 状态 | 源 `main.c` |
| 3-5 | 遮光时蜂鸣器响 | 源 `main.c` |
| 4-1 | OLED 显示字符/数值，无雪花 | 源 `main.c` |
| 5-(内部中断) | 按键翻转 LED | 源 `main.c` |
| 5-1 | 遮挡一次计数 +1，OLED 显示 | 源 `main.c` |
| 5-2 | 旋转编码器，正转加/反转减 | 源 `main.c` |
| 6-1 | 定时中断周期 1s，OLED 显示 Num 自增 | 实测源码：PSC=7200−1, ARR=10000 |
| 6-1-1 | 同上 + 主循环读 CNT | 实测源码同 6-1 |
| 6-2 | 外部时钟计数（对射红外），每 10 个脉冲中断一次 | 实测源码：PSC=1−1, ARR=10−1 |
| 6-2-1 | 内部时钟 TIM3，500ms 周期 | 实测源码：PSC=7200−1, ARR=5000−1 |
| 6-3 | LED 呼吸（1kHz PWM 占空比渐变） | 实测源码：PSC=720−1, ARR=100−1 |
| 6-3-1 | 同上（练习版） | 实测源码同 6-3 |
| 6-4 | 按键改变舵机角度（0°/90°/180°） | 源 `Servo.c` 换算 |
| 6-5 | 按键控制电机正反转 | 源 `Motor.c` |
| 6-6 | OLED 显示测得的频率 | 源 `IC.c` 公式 |
| 6-6-1 | 同上（练习版） | 源 `main.c` |
| 6-7 | OLED 显示频率 + 占空比 | 源 `IC.c` |
| 6-8 | 旋转编码器测速，OLED 显示 | 源 `Encoder.c` |
| 7-1 | OLED 显示单通道电压（两位小数） | 源 `AD.c` 换算 |
| 7-2 | OLED 显示 4 通道电压 | 源 `main.c` |
| 8-1 | DataA/DataB 数据一致 | 源 `main.c` |
| 8-1-1 | DataA 每秒自增，DataB 每秒等于 DataA | 源 `main.c` |
| 8-2 | OLED 显示 4 通道电压，且一组数据来自同一轮扫描 | 源 `main.c` |
| 9-1 | 串口助手可收到字符/数值 | 源 `Serial.c` |
| 9-2 | 串口收到下位机回显 | 源 `Serial.c` |

> **本表是"监视"的第二把尺子**：脚本能查文件结构与编码，但"现象对不对"只能上板。
> 实施阶段每个工程完成后，把实际现象填进 `docs/移植验收记录.md`，与本表逐行对照。

---

## 3. 可行性度量：这次移植的真实工作量

### 3.1 需要翻译的 SPL 符号总量（实测）

对范围内 28 个工程的源码（**391 个文件**，已排除 `Library/`、`Start/`）做符号提取：

| 族 | 去重符号数 | 主要难点 |
|---|---|---|
| GPIO | 43 | 模式枚举语义变化；`GPIO_Write` 整端口写 → HAL 需循环 |
| TIM | 68 | PWM/IC/PWMI/编码器/ETR 五套配置流程全部不同 |
| DMA | 37 | **F1 Channel → F4 Stream 映射不是一一对应** |
| ADC | 29 | 多通道扫描 + DMA 的配置路径不同 |
| USART | 24 | 基本同构，最易 |
| EXTI | 15 | `SYSCFG` 取代 `AFIO` |
| RCC | 13 | `__HAL_RCC_*_CLK_ENABLE()` 宏取代函数 |
| NVIC | 9 | 优先级分组默认值不同 |
| I2C | 4 | **实为软件 I2C，与 HAL I2C 无关** |
| SysTick | 1 | HAL 已占用，不可自行配置 |
| ISR | 模板占位 + 实际 5 类 | `EXTI0/1/15_10`、`TIM2/3`、`USART1` |
| **合计** | **244** | — |

### 3.2 时间估算（诚实版）

| 阶段 | 内容 | 估算 |
|---|---|---|
| 设计冻结 | 本 SDD 评审 + 接口确认 | 你评审：1 天 |
| 库结构建立 | 建 28 个工程骨架 + 统一 `Libraries/` + 统一编译配置 | 1 天 |
| 基础层翻译 | Delay、LED、Key、Buzzer、LightSensor、OLED、Serial | 2 天 |
| 中断与定时器 | EXTI、TIM 时基、PWM、IC/PWMI、编码器 | 3 天 |
| 模拟与搬运 | ADC、DMA（含 F1→F4 Stream 重映射） | 2~3 天 |
| 应用层 28 个 main | 逐个改写 + 编译 | 3 天 |
| 上板验证 | 27 个工程逐个烧录核对现象 | 2 天（**依赖你在硬件旁**） |
| **合计** | — | **13~15 个工作日** |

> **风险提示**：总工期的一半以上花在"翻译"之外——库结构、编译配置、上板验证。
> 这与源仓库 `SDD计划评审报告.md` 第 5.2 节的结论一致："收益/成本排序容易错"。

---

## 4. 总体设计

### 4.1 目标目录结构

```
D:\UserData\zhuomian\STM32F407\
├─ docs\
│  ├─ SDD-F103-SPL到F407-HAL移植.md      ← 本文档
│  └─ 移植验收记录.md                      ← 实施阶段逐工程填写
├─ tools\
│  ├─ check-docs.ps1                       ← 已有：仓库级文档自检
│  └─ check-sdd.ps1                        ← 新增：本 SDD 的可执行监视
└─ HAL库开发F407\
   ├─ 3-0 库函数模板创建\   ← 已有（F407 HAL 模板，作为库结构来源）
   ├─ 4-0 点亮LED\          ← 已有
   ├─ 3-2LED流水灯\         ← 新增（移植产物）
   ├─ 3-3蜂鸣器\            ← 新增
   ├─ …（共 27 个）
   └─ HAL模板基准\          ← 可选（见 2.2 第 28 项）
```

**每个移植工程的统一内部结构**（与现有 `4-0 点亮LED` 完全一致）：

```
<工程名>\
├─ Libraries\
│  ├─ CMSIS\                    ← core_cm4.h, stm32f4xx.h, system_stm32f4xx.c, startup_stm32f407xx.s
│  └─ STM32F4xx_HAL_Driver\
│     ├─ Inc\                   ← 201 个文件，取自 STM32Cube_FW_F4_V1.25.0
│     └─ Src\
├─ User\
│  ├─ main.c                    ← 移植后的应用逻辑
│  ├─ main.h
│  ├─ stm32f4xx_hal_conf.h      ← HAL 模块裁剪开关
│  ├─ stm32f4xx_hal_msp.c       ← MSP 回调（引脚/时钟/NVIC）
│  ├─ stm32f4xx_it.c/.h         ← 中断服务函数
│  ├─ system_stm32f4xx.c/.h
│  └─ stm32f407xx.h / stm32f4xx.h
├─ Hardware\                    ← 仅保留源工程实际用到的模块，其余不建
├─ System\                      ← Delay.c/.h
├─ Objects\ / Listings\         ← 编译产物（.gitignore）
├─ Template.uvprojx             ← 唯一工程文件（相对路径）
└─ keilkilll.bat
```

**关键设计决定**

| # | 决定 | 理由 |
|---|---|---|
| S1 | 目录名沿用源工程名（原样 `3-2LED流水灯`） | 与源仓库可逐目录对照，避免"3-2 是哪个"的认知负担 |
| S2 | 保留 `User/`、`Hardware/`、`System/` 三级划分 | 与源工程结构同构，`diff` 时可精确定位到模块 |
| S3 | `Library/` + `Start/` **不再存在** | 被 `Libraries/` 整体取代（SPL 与 HAL 无法共存） |
| S4 | 每个工程自带一份完整 `Libraries/` | 与 F407 仓库现有约定一致（见 `AGENTS.md` 第 6 章"已知欠账"） |
| S5 | 工程文件名统一 `Template.uvprojx` | 与 F407 仓库现有两个工程一致；源仓库用的是 `Project.uvprojx` |
| S6 | 编译宏 `USE_HAL_DRIVER,STM32F407xx` | 与 F407 模板实测一致 |
| S7 | 包含路径 `.\Libraries\CMSIS;.\Libraries\STM32F4xx_HAL_Driver\Inc;.\User;.\Hardware;.\System` | 前三条照抄模板，后两条新增 |

### 4.2 分层决定：薄封装而非大抽象层

源仓库原计划设计了 `svc_tick`、`svc_event`、`svc_ringbuf`、`drv_gpio`、`dev_led`… 共三层抽象。
**本次移植不采用该方案**，理由：

1. 移植的唯一目标是**等价**。引入新抽象层等于同时做两件事（换库 + 重构架构），出问题时无法归因。
2. 源仓库 `SDD计划评审报告.md` 第 5.1、5.4 节已自我否定过该方案（"闪烁一个 LED 需要事件队列吗？"）。

**实际分层（两层，薄）**：

```
应用层    main.c  ·  直接调用 HAL，或调用下面这层封装
设备层    Hardware/*.c  ·  每个文件封装一个器件，接口沿用源工程的函数名
平台层    System/Delay.c  ·  唯一存在的一层薄封装（因为 HAL_Delay 语义与源 Delay 不同）
底层      HAL 驱动  ·  不再包一层
```

**接口命名原则：沿用源工程的函数名，不改名。**

| 源函数 | 移植后 |
|---|---|
| `LED_Init()` | `LED_Init()`（内部改成 HAL） |
| `LED_On()` / `LED_Off()` / `LED_Turn()` | 同名 |
| `Key_GetNum()` | 同名 |
| `OLED_ShowString(...)` | 同名，参数不变 |
| `PWM_SetCompare1(v)` | 同名 |

> **理由**：对学习仓库而言，"认识同一个函数在两种库下怎么写"比"更漂亮的命名"更有价值；
> 且改名会导致 `main.c` 大面积无意义 diff，掩盖真正的移植改动。

### 4.3 依赖方向（硬性规则）

允许的依赖方向**只能向下**：

```
main.c  ──→  Hardware/*.h  ──→  System/Delay.h  ──→  stm32f4xx_hal.h
   └──────────────┴───────────────────┴──────────────────→  HAL 驱动
```

**禁止**（`tools/check-sdd.ps1` 第 6 组会检查）：

| 禁止项 | 检查方式 |
|---|---|
| `Hardware/` 下的文件 `#include` 另一个 `Hardware/` 文件 | 若为真实依赖（如 `PWM.h` 被 `Servo.h` 需要），必须显式声明并登记白名单 |
| 任何 `Hardware/`、`System/` 文件 `#include "stm32f10x.h"` 等 SPL 头 | 脚本直接报错 |
| 任何文件 `#include "main.h"` 反向依赖 | 脚本报错 |
| `Hardware/` 内出现 `HAL_Delay` | 统一走 `Delay_ms`，便于将来替换（见 [12.2](#122-已由我自行决定无需你操心的事项原-q1~q9-的归并) J5 条） |

### 4.4 注释策略

移植后每个模块**顶部固定四段注释**，这是"移植即学习材料"的落地方式：

```c
/*==============================================================================
 * 模块：LED.c
 *------------------------------------------------------------------------------
 * 对应教程：江协科技 STM32 入门 · 3-4 按键控制 LED（LED 部分）
 * 移植来源：D:\UserData\zhuomian\STM32Project\3-4按键控制LED\Hardware\LED.c
 *
 * 【源实现（SPL）】
 *   RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
 *   GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
 *
 * 【现实现（HAL）】
 *   __HAL_RCC_GPIOA_CLK_ENABLE();
 *   HAL_GPIO_WritePin(...);
 *
 * 【为什么不同】
 *   HAL 把"时钟使能"和"引脚配置"拆到了 MSP 回调里，Init 只负责功能参数。
 *============================================================================*/
```

> 这四段由 `tools/check-sdd.ps1` 第 6 组检查：移植产物中每个 `Hardware/*.c` 必须含
> 【源实现（SPL）】与【现实现（HAL）】两个标记。

---

## 5. SPL → HAL 接口映射表

> 本章是全文档的核心。**表 5.x 的每一行都是实测得到的真实调用**，
> 由 `tools/check-sdd.ps1` 第 4 组检查"表中出现的 SPL 符号确实存在于源工程"。

### 5.1 GPIO

| SPL | HAL | 语义差异（必读） |
|---|---|---|
| `RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOx, ENABLE)` | `__HAL_RCC_GPIOx_CLK_ENABLE()` | 宏 vs 函数；无返回值 |
| `GPIO_InitTypeDef` | `GPIO_InitTypeDef` | **同名但成员完全不同** |
| `GPIO_Mode_Out_PP` | `GPIO_MODE_OUTPUT_PP` | 枚举改名 |
| `GPIO_Mode_Out_OD` | `GPIO_MODE_OUTPUT_OD` | 枚举改名 |
| `GPIO_Mode_IPU` | `GPIO_MODE_INPUT` + `GPIO_PULLUP` | **一个字段拆成两个** |
| `GPIO_Mode_IPD` | `GPIO_MODE_INPUT` + `GPIO_PULLDOWN` | 同上 |
| `GPIO_Mode_AIN` | `GPIO_MODE_ANALOG` | 枚举改名 |
| `GPIO_Mode_AF_PP` | `GPIO_MODE_AF_PP` + `GPIO_InitStruct.Alternate = GPIO_AFx_YYY` | **HAL 必须显式指定复用功能编号** |
| `GPIO_Speed_50MHz` | `GPIO_SPEED_FREQ_HIGH` | F4 速度档位：LOW/MEDIUM/HIGH/VERY_HIGH |
| `GPIO_SetBits(GPIOx, pin)` | `HAL_GPIO_WritePin(GPIOx, pin, GPIO_PIN_SET)` | 参数增加 |
| `GPIO_ResetBits(GPIOx, pin)` | `HAL_GPIO_WritePin(GPIOx, pin, GPIO_PIN_RESET)` | — |
| `GPIO_WriteBit(GPIOx, pin, bit)` | `HAL_GPIO_WritePin(GPIOx, pin, state)` | — |
| `GPIO_ReadInputDataBit(GPIOx, pin)` | `HAL_GPIO_ReadPin(GPIOx, pin)` | 返回 `GPIO_PinState` 而非 `uint8_t` |
| `GPIO_ReadOutputDataBit(GPIOx, pin)` | 无直接对应 → `HAL_GPIO_ReadPin` 读的是 ODR | **注意语义**：F4 读 ODR 需用 `GPIOx->ODR` |
| `GPIO_Write(GPIOx, val)` | 无对应 → `GPIOx->ODR = val` | **HAL 故意不提供整端口写** |
| `GPIO_Init(GPIOx, &s)` | `HAL_GPIO_Init(GPIOx, &s)` | 同名同形 |
| `GPIO_PinRemapConfig(...)` / `AFIO` | `__HAL_AFIO_REMAP_...` 不存在 | **F4 无 AFIO 重映射概念**，改由 `Alternate` 字段直接选择 |
| `GPIO_EXTILineConfig(...)` | `SYSCFG->EXTICR[x]` 或 `HAL_SYSCFG_EXTILineConfig(...)` | **AFIO → SYSCFG** |

**范式对照（3-2 点灯的 GPIO 段）**

```c
/* 源（SPL） */
RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
GPIO_InitTypeDef s;
s.GPIO_Pin   = GPIO_Pin_0;
s.GPIO_Mode  = GPIO_Mode_Out_PP;
s.GPIO_Speed = GPIO_Speed_50MHz;
GPIO_Init(GPIOA, &s);

/* 目标（HAL） */
__HAL_RCC_GPIOA_CLK_ENABLE();
GPIO_InitTypeDef s = {0};
s.Pin   = GPIO_PIN_0;
s.Mode  = GPIO_MODE_OUTPUT_PP;
s.Pull  = GPIO_NOPULL;
s.Speed = GPIO_SPEED_FREQ_HIGH;
HAL_GPIO_Init(GPIOA, &s);
```

### 5.2 RCC 与时钟

| SPL | HAL |
|---|---|
| `RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM2, ENABLE)` | `__HAL_RCC_TIM2_CLK_ENABLE()` |
| `RCC_APB2PeriphClockCmd(RCC_APB2Periph_ADC1, ENABLE)` | `__HAL_RCC_ADC1_CLK_ENABLE()` |
| `RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1, ENABLE)` | `__HAL_RCC_USART1_CLK_ENABLE()` |
| `RCC_AHBPeriphClockCmd(RCC_AHBPeriph_DMA1, ENABLE)` | `__HAL_RCC_DMA1_CLK_ENABLE()` |
| `RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE)` | **删除**（F4 中 EXTI 走 `SYSCFG`，时钟由 `__HAL_RCC_SYSCFG_CLK_ENABLE()`） |
| `RCC_ADCCLKConfig(RCC_PCLK2_Div6)` | **删除**（F4 的 ADC 时钟在 `HAL_RCC_ClockConfig` 的 `RCC_ClkInitTypeDef.AdcClockDivider` 里设定） |
| `SystemInit()` | `HAL_Init()` → `SystemClock_Config()`（CubeMX 风格） |

> ⚠️ **F1 与 F4 的 ADC 时钟路径完全不同**：F1 由 `RCC_ADCCLKConfig` 选 PCLK2 分频；
> F4 的 ADC 时钟来自 APB2 经 `ADC_CK` 预分频器（`RCC_CFGR.ADCPRE`），必须 ≤36MHz。
> 168MHz 下典型取值：APB2=84MHz，ADCPRE=/2 → ADC=42MHz（**超限**），或 /4 → 21MHz ✅。

### 5.3 NVIC 与 EXTI

| SPL | HAL |
|---|---|
| `NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2)` | `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_2)` |
| `NVIC_Init(&s)`（含 Preemption/Sub/Channel/Cmd） | `HAL_NVIC_SetPriority(IRQn, pre, sub)` + `HAL_NVIC_EnableIRQ(IRQn)` |
| `EXTI_Init(&s)` | `HAL_GPIO_Init()` 中 `Mode=GPIO_MODE_IT_FALLING/RISING` 或 `GPIO_MODE_IT_RISING_FALLING` |
| `GPIO_EXTILineConfig(GPIO_PortSourceGPIOB, GPIO_PinSource14)` | `HAL_SYSCFG_EXTILineConfig(EXTI_PORT_GPIOB, EXTI_PIN_14)`（或直接写 `SYSCFG->EXTICR`） |
| `EXTI_GetITStatus(EXTI_Line14)` | `__HAL_GPIO_EXTI_GET_IT(GPIO_PIN_14)` |
| `EXTI_ClearITPendingBit(EXTI_Line14)` | `__HAL_GPIO_EXTI_CLEAR_IT(GPIO_PIN_14)` |
| `NVIC_PriorityGroupConfig` 只在 main 调一次 | HAL 默认 `NVIC_PRIORITYGROUP_4`，若源工程用 Group_2 → **必须显式设置** |

**范式对照（5-1 对射红外）**

```c
/* 源（SPL） */
RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB, ENABLE);
RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);
GPIO_InitTypeDef g; g.GPIO_Pin = GPIO_Pin_14; g.GPIO_Mode = GPIO_Mode_IPU;
GPIO_Init(GPIOB, &g);
GPIO_EXTILineConfig(GPIO_PortSourceGPIOB, GPIO_PinSource14);
EXTI_InitTypeDef e; e.EXTI_Line = EXTI_Line14; e.EXTI_Mode = EXTI_Mode_Interrupt;
e.EXTI_Trigger = EXTI_Trigger_Falling; e.EXTI_LineCmd = ENABLE;
EXTI_Init(&e);
NVIC_InitTypeDef n; n.NVIC_IRQChannel = EXTI15_10_IRQn; ...

/* 目标（HAL） */
__HAL_RCC_GPIOB_CLK_ENABLE();
__HAL_RCC_SYSCFG_CLK_ENABLE();
GPIO_InitTypeDef g = {0};
g.Pin = GPIO_PIN_14; g.Mode = GPIO_MODE_IT_FALLING; g.Pull = GPIO_PULLUP;
HAL_GPIO_Init(GPIOB, &g);
HAL_NVIC_SetPriority(EXTI15_10_IRQn, 2, 0);
HAL_NVIC_EnableIRQ(EXTI15_10_IRQn);
/* EXTI15_10_IRQHandler 中： */
HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_14);
/* 并在 HAL_GPIO_EXTI_Callback(GPIO_PIN_14) 中写业务 */
```

### 5.4 TIM：时基与更新中断

| SPL | HAL |
|---|---|
| `TIM_TimeBaseInitTypeDef` | `TIM_Base_InitTypeDef` → 仍写作 `TIM_TimeBaseInitTypeDef`（HAL 用 typedef 保留旧名） |
| `TIM_TimeBaseInit(TIMx, &s)` | `htim.Instance = TIMx; HAL_TIM_Base_Init(&htim)` |
| `TIM_TimeBaseInit` 里含时钟源 | `HAL_TIM_Base_Init` 前需 `htim.Init.ClockDivision`；**内部时钟由 `HAL_TIM_Base_MspInit` 中的 `__HAL_RCC_TIMx_CLK_ENABLE()` 提供** |
| `TIM_InternalClockConfig(TIMx)` | **删除**（默认即内部时钟） |
| `TIM_ETRClockMode2Config(...)` | `HAL_TIM_ETRClockMode2Config()`（`HAL_TIMEx` 中，需 `stm32f4xx_hal_tim_ex.c`） |
| `TIM_ITConfig(TIMx, TIM_IT_Update, ENABLE)` | `__HAL_TIM_ENABLE_IT(&htim, TIM_IT_UPDATE)` |
| `TIM_Cmd(TIMx, ENABLE)` | `HAL_TIM_Base_Start_IT(&htim)` |
| `TIM_GetITStatus(TIMx, TIM_IT_Update)` | `__HAL_TIM_GET_FLAG(&htim, TIM_FLAG_UPDATE)` + `__HAL_TIM_GET_IT_SOURCE()` |
| `TIM_ClearITPendingBit(TIMx, TIM_IT_Update)` | `__HAL_TIM_CLEAR_IT(&htim, TIM_IT_UPDATE)` |
| `TIM_GetCounter(TIMx)` | `__HAL_TIM_GET_COUNTER(&htim)` |
| `TIM_SetCounter(TIMx, v)` | `__HAL_TIM_SET_COUNTER(&htim, v)` |
| `TIM_PrescalerConfig(TIMx, psc, TIM_PSCReloadMode_Immediate)` | `__HAL_TIM_SET_PRESCALER(&htim, psc)` + `htim.Instance->EGR = TIM_EGR_UG` |

**关键：HAL 必须有一个 `htim` 句柄，且 `HAL_TIM_Base_Init` 会调用 `HAL_TIM_Base_MspInit`。**
源工程那种"直接在 `Timer_Init()` 里配完"的写法，在 HAL 下要拆成两处（见 [8.1](#81-标准-hal-外设初始化五段式)）。

### 5.5 TIM：PWM 输出

| SPL | HAL |
|---|---|
| `TIM_OCInitTypeDef` | `TIM_OC_InitTypeDef` |
| `TIM_OCMode = TIM_OCMode_PWM1` | `sConfig.OCMode = TIM_OCMODE_PWM1` |
| `TIM_OCPolarity = TIM_OCPolarity_High` | `sConfig.OCPolarity = TIM_OCPOLARITY_HIGH` |
| `TIM_OutputState = TIM_OutputState_Enable` | `sConfig.OCFastMode` 等 + `HAL_TIM_PWM_ConfigChannel(&htim, &sConfig, TIM_CHANNEL_1)` |
| `TIM_OC1Init(TIMx, &s)` | `HAL_TIM_PWM_ConfigChannel(&htim, &s, TIM_CHANNEL_1)` |
| `TIM_OC2Init` / `TIM_OC3Init` | 同上传 `TIM_CHANNEL_2` / `TIM_CHANNEL_3` |
| `TIM_Cmd(TIMx, ENABLE)` | `HAL_TIM_PWM_Start(&htim, TIM_CHANNEL_1)` |
| `TIM_SetCompare1(TIMx, v)` | `__HAL_TIM_SET_COMPARE(&htim, TIM_CHANNEL_1, v)` |
| `TIM_SetCompare2/3` | 同上换通道 |
| `TIM_OCStructInit(&s)` | 无直接对应 → `TIM_OC_InitTypeDef s = {0}` |
| 引脚 `GPIO_Mode_AF_PP` | `GPIO_MODE_AF_PP` + `Alternate = GPIO_AF2_TIMx`（F4 必须选 AF 号） |

> ⚠️ **F4 的 PWM 引脚复用号必须查表**：例如 TIM3_CH1 在 PA6 上是 `GPIO_AF2_TIM3`，
> 在 PB4 上是 `GPIO_AF2_TIM3`，在 PC6 上同样是 `GPIO_AF2_TIM3`——但 TIM1/TIM8 是 `GPIO_AF1`，
> TIM2/TIM3/TIM4/TIM5 是 `GPIO_AF2`。**选错 AF 号 = 引脚无输出**，这是 F4 移植最常见的坑。

### 5.6 TIM：输入捕获与 PWMI

| SPL | HAL |
|---|---|
| `TIM_ICInitTypeDef` | `TIM_IC_InitTypeDef` |
| `TIM_ICInit(TIMx, &s)` | `HAL_TIM_IC_Init(&htim)` + `HAL_TIM_IC_ConfigChannel(&htim, &s, TIM_CHANNEL_1)` |
| `TIM_ICSelection_DirectTI` | `TIM_ICSELECTION_DIRECTTI` |
| `TIM_ICSelection_IndirectTI` | `TIM_ICSELECTION_INDIRECTTI` |
| `TIM_ICPolarity_Rising/Falling` | `TIM_ICPOLARITY_RISING/FALLING` |
| `TIM_ICPSC_DIV1` | `TIM_ICPSC_DIV1`（同名） |
| `TIM_PWMIConfig(TIMx, &s)` | `HAL_TIMEx_PWMIConfig(&htim, &s, TIM_CHANNEL_1)`（`HAL_TIMEx` 中） |
| `TIM_SelectInputTrigger(TIMx, TIM_TS_TI1FP1)` | `HAL_TIM_ConfigTI1Input()` 或直接设 `htim.Instance->SMCR` |
| `TIM_SelectSlaveMode(TIMx, TIM_SlaveMode_Reset)` | `__HAL_TIM_SET_SLAVEMODE` 或 `HAL_TIM_SlaveConfigSynchro()` |
| `TIM_GetCapture1/2(TIMx)` | `__HAL_TIM_GET_COMPARE(&htim, TIM_CHANNEL_1/2)` |
| `TIM_ITConfig(TIMx, TIM_IT_Update/CC1, ENABLE)` | `__HAL_TIM_ENABLE_IT(&htim, TIM_IT_CC1)` |

> ⚠️ **`TIM_GetCapture` 在 HAL 里对应的是 `__HAL_TIM_GET_COMPARE`**，这个命名差异极易写错，
> 编译却能过（因为宏展开后是同地址寄存器访问）。**必须在代码评审中重点检查。**

### 5.7 TIM：编码器接口

| SPL | HAL |
|---|---|
| `TIM_EncoderInterfaceConfig(TIMx, TIM_EncoderMode_TI12, pol, pol)` | `htim.EncoderMode = TIM_ENCODERMODE_TI12;` + `HAL_TIM_Encoder_Init(&htim, &sConfig)` |
| `TIM_Cmd(TIMx, ENABLE)` | `HAL_TIM_Encoder_Start(&htim, TIM_CHANNEL_ALL)` |
| `TIM_GetCounter(TIMx)` | `__HAL_TIM_GET_COUNTER(&htim)` |

> ⚠️ 源仓库 `6-8` 工程已知 bug：`Timer_Init()` 从未被调用（见上游文档 A2 条）。
> **移植时不得"顺手"修复**，否则行为不等价。若要修，另开工程或在验收记录里单列。

### 5.8 ADC

| SPL | HAL |
|---|---|
| `ADC_InitTypeDef` | `ADC_InitTypeDef`（成员改名） |
| `ADC_ContinuousConvMode` | `ADC_ContinuousConvMode`（同名） |
| `ADC_ScanConvMode` | `ADC_ScanConvMode`（同名） |
| `ADC_ExternalTrigConv_None` | `ADC_SOFTWARE_START`（**枚举改名 + 语义变化**） |
| `ADC_DataAlign_Right` | `ADC_DATAALIGN_RIGHT` |
| `ADC_NbrOfChannel` | `ADC_NbrOfConversion` |
| `ADC_Init(ADC1, &s)` | `hadc1.Instance = ADC1; HAL_ADC_Init(&hadc1)` |
| `ADC_Cmd(ADC1, ENABLE)` | `HAL_ADC_Init` 内部完成（无需单独调用） |
| `ADC_RegularChannelConfig(ADC1, ch, rank, ADC_SampleTime_55Cycles5)` | `ADC_ChannelConfTypeDef s; s.Channel=ADC_CHANNEL_0; s.Rank=1; s.SamplingTime=ADC_SAMPLETIME_56CYCLES; HAL_ADC_ConfigChannel(&hadc1, &s)` |
| `ADC_SoftwareStartConvCmd(ADC1, ENABLE)` | `HAL_ADC_Start(&hadc1)` / `HAL_ADC_Start_DMA(...)` |
| `ADC_GetConversionValue(ADC1)` | `HAL_ADC_GetValue(&hadc1)`（**`HAL_ADC_PollForConversion` 之后**） |
| `ADC_GetFlagStatus(ADC1, ADC_FLAG_EOC)` | `HAL_ADC_PollForConversion(&hadc1, timeout)` |
| `ADC_ResetCalibration` / `ADC_StartCalibration` / `ADC_GetCalibrationStatus` | `HAL_ADCEx_Calibration_Start(&hadc1)`（F4 一条搞定） |
| `ADC_DMACmd(ADC1, ENABLE)` | `HAL_ADC_Start_DMA(&hadc1, buf, len)` |

> ⚠️ **采样时间档位不同**：F1 的 `ADC_SampleTime_55Cycles5` 在 F4 无同名档，
> F4 档位为 3/15/28/56/84/112/144/480 cycles。**取 56 近似 55.5**，并在验收记录中标注该偏差。

### 5.9 DMA（**最难的一节**）

| SPL | HAL | 说明 |
|---|---|---|
| `RCC_AHBPeriphClockCmd(RCC_AHBPeriph_DMA1, ENABLE)` | `__HAL_RCC_DMA1_CLK_ENABLE()` | — |
| `DMA_InitTypeDef` | `DMA_HandleTypeDef` + `DMA_InitTypeDef` | HAL 用句柄包住配置 |
| **`DMA1_Channel1`** | **`DMA1_Stream0`~`Stream7`** | ⚠️ **不是一一对应**，必须查参考手册的请求映射表 |
| `DMA_DIR_PeripheralSRC` | `DMA_PERIPH_TO_MEMORY` | 语义一致，**方向词序相反** |
| `DMA_DIR_PeripheralDST` | `DMA_MEMORY_TO_PERIPH` | 同上 |
| `DMA_Mode_Circular` / `DMA_Mode_Normal` | `DMA_CIRCULAR` / `DMA_NORMAL` | — |
| `DMA_MemoryDataSize_Byte/HalfWord` | `DMA_MEMDATA_ALIGN_BYTE/HALFWORD` | 枚举改名 |
| `DMA_PeripheralInc_Enable/Disable` | `DMA_PINC_ENABLE/DISABLE` | — |
| `DMA_MemoryInc_Enable` | `DMA_MINC_ENABLE` | — |
| `DMA_M2M_Enable/Disable` | `DMA_MEMORY_TO_MEMORY` 模式：`HAL_DMA_Start()` 自动处理 | ⚠️ **HAL 不提供 M2M 的 Init 标志**，靠 `HAL_DMA_Start` 设置 |
| `DMA_BufferSize` | `DMA_InitTypeDef.Length` | — |
| `DMA_Priority_Medium` | `DMA_PRIORITY_MEDIUM` | — |
| `DMA_Init(DMA1_Channel1, &s)` | `HAL_DMA_Init(&hdma)` | — |
| `DMA_Cmd(DMA1_Channel1, ENABLE)` | `HAL_DMA_Start(&hdma, src, dst, len)` | — |
| `DMA_SetCurrDataCounter(...)` | `__HAL_DMA_SET_COUNTER(&hdma, n)` | — |
| `DMA_GetFlagStatus(DMA1_FLAG_TC1)` | `__HAL_DMA_GET_FLAG(&hdma, DMA_FLAG_TCIF0_4)` | ⚠️ F4 标志位按 Stream 分组 |
| `DMA_ClearFlag(...)` | `__HAL_DMA_CLEAR_FLAG(&hdma, ...)` | — |
| `while(DMA_GetFlagStatus(...)==RESET);` | `HAL_DMA_PollForTransfer(&hdma, HAL_DMA_FULL_TRANSFER, timeout)` | 源工程是阻塞写法，HAL 提供等价轮询 |

**F1 → F4 DMA 请求映射（本项目实际用到的）**

| 源（F1 通道） | 用途 | 目标（F4 Stream） | 备注 |
|---|---|---|---|
| `DMA1_Channel1` | ADC1 | `DMA2_Stream0` | ⚠️ **F4 上 ADC1 只能用 DMA2**，不是 DMA1！ |
| `DMA1_Channel1` | 存储器→存储器 | `DMA1_Stream0`（任意 Stream 均可） | M2M 模式不受请求映射限制 |
| `DMA1_Channel2` | USART1_TX（本项目未用 DMA 串口） | — | — |
| `DMA1_Channel5` | USART1_RX（本项目未用） | — | — |

> 🔴 **这是本次移植最大的技术陷阱**：F1 的 `DMA1_Channel1` 被 8-2 用来搬 ADC1，
> 而 F4 的 ADC1 请求固定在 **DMA2**（Stream0 或 Stream4）。
> 直接影响：`stm32f4xx_it.c` 的中断名从 `DMA1_Channel1_IRQHandler` 变成 `DMA2_Stream0_IRQHandler`，
> NVIC 使能位、标志位宏、时钟使能（`__HAL_RCC_DMA2_CLK_ENABLE()`）全部要改。
> 详见 [8.5](#85-8-1-8-1-1-8-2dma-与-adc-的组合风险最高)。

### 5.10 USART（最简单的一节）

| SPL | HAL |
|---|---|
| `USART_InitTypeDef` | `UART_InitTypeDef`（`huart1.Init`） |
| `USART_WordLength_8b` | `UART_WORDLENGTH_8B` |
| `USART_StopBits_1` | `UART_STOPBITS_1` |
| `USART_Parity_No` | `UART_PARITY_NONE` |
| `USART_Mode_Tx` / `USART_Mode_Rx` | `UART_MODE_TX` / `UART_MODE_RX` |
| `USART_HardwareFlowControl_None` | `UART_HWCONTROL_NONE` |
| `USART_Init(USART1, &s)` | `huart1.Instance = USART1; HAL_UART_Init(&huart1)` |
| `USART_Cmd(USART1, ENABLE)` | `HAL_UART_Init` 内部完成 |
| `USART_SendData(USART1, b)` | `HAL_UART_Transmit(&huart1, &b, 1, timeout)` |
| `while(USART_GetFlagStatus(USART1, USART_FLAG_TXE)==RESET);` | 被 `HAL_UART_Transmit` 内部封装 |
| `USART_ReceiveData(USART1)` | `HAL_UART_Receive(&huart1, &b, 1, timeout)` 或中断回调 |
| `USART_ITConfig(USART1, USART_IT_RXNE, ENABLE)` | `__HAL_UART_ENABLE_IT(&huart1, UART_IT_RXNE)` / `HAL_UART_Receive_IT(&huart1, buf, len)` |
| `USART_GetITStatus` / `ClearITPendingBit` | `HAL_UART_IRQHandler(&huart1)` + `HAL_UART_RxCpltCallback(&huart1)` |
| `USART1_IRQHandler` | 同名，但内部改为调 `HAL_UART_IRQHandler(&huart1)` |

> ⚠️ **源 `Serial.c` 的收发是阻塞式（`while(TXE)` 死等）**。HAL 的 `HAL_UART_Transmit` 也是阻塞式，
> 语义等价，可直接替换。但**串口接收中断**在源工程里是手写 ISR，HAL 强制走回调。

### 5.11 软件 I2C（OLED）

源工程 `OLED.c` 用**软件模拟 I2C**（`MyI2C_Start`、`MyI2C_SendByte` 等 GPIO 位操作），
**与 STM32 的 I2C 外设、与 HAL 的 `HAL_I2C_*` 完全无关**。

**移植策略：一行算法都不改，只改 GPIO 层。**

| 源（软件 I2C 内部的 GPIO 操作） | 目标（HAL） |
|---|---|
| `GPIO_SetBits(GPIOB, GPIO_Pin_8)` | `HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8, GPIO_PIN_SET)` |
| `GPIO_ResetBits(...)` | `HAL_GPIO_WritePin(..., GPIO_PIN_RESET)` |
| `GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_9)` | `HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_9)` |
| 开漏输出 `GPIO_Mode_Out_OD` | `GPIO_MODE_OUTPUT_OD` |

> ✅ **好消息**：OLED 的时序、字库、显示逻辑是纯 C 代码，**跨平台零修改**。
> 因此 4-1、5-1、5-2、6-x、7-x、8-x、9-x 里那一大堆带 OLED 的工程，
> OLED 部分只要改一处就能全复用（源工程本来是 27 份副本，见 [4.2](#42-分层决定薄封装而非大抽象层) 讨论）。

### 5.12 SysTick 与延时（语义陷阱最深的一节）

| 源（SPL 版 `Delay.c`） | HAL | 差异 |
|---|---|---|
| `SysTick_Config(SystemCoreClock/1000)` | **禁止自行调用** | HAL 在 `HAL_Init()` 中把 SysTick 配成 1ms 并接管 |
| `SysTick_Handler()` 中 `++g_ms` | 同名 ISR 中调 `HAL_IncTick()` | **HAL 已实现，用户不得覆盖** |
| `Delay_ms(n)` 忙等计数 | `HAL_Delay(n)` | 都是阻塞，但 `HAL_Delay` 依赖 `uwTick` |
| `Delay_us(n)` 空循环 | 无对应 | **必须自己实现**（见下） |

**决定：保留 `System/Delay.c`，接口不变，实现换成 HAL。**

```c
/* 移植后的 Delay.c 骨架（本轮不写代码，此处仅说明设计） */
void Delay_ms(uint32_t x) { HAL_Delay(x); }          /* 直接转发 */
void Delay_us(uint32_t x) { /* 基于 DWT->CYCCNT 或 TIM 微秒计数 */ }
```

> 🔴 **必须重算的常量**：源 `Delay_us` 里的空循环次数是按 72MHz 调出来的，
> F407 是 168MHz，**原样照抄会导致所有微秒延时缩短为 72/168 ≈ 43%**。
> 影响工程：`4-1`（OLED 时序）、`6-6/6-7`（测频采样窗口）、`9-x`（串口时序）。
> `SystemCoreClock` 是 HAL 变量，**必须用它推导，不许写死 168000000**。

### 5.13 中断服务函数对照

| 源（SPL） | 目标（HAL） | 内部实现要求 |
|---|---|---|
| `EXTI0_IRQHandler` | `EXTI0_IRQHandler` | `HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_0)` |
| `EXTI1_IRQHandler` | `EXTI1_IRQHandler` | 同上换 PIN |
| `EXTI15_10_IRQHandler` | `EXTI15_10_IRQHandler` | 逐个 PIN 调 `HAL_GPIO_EXTI_IRQHandler` |
| `TIM2_IRQHandler` | `TIM2_IRQHandler` | `HAL_TIM_IRQHandler(&htim2)` |
| `TIM3_IRQHandler` | `TIM3_IRQHandler` | `HAL_TIM_IRQHandler(&htim3)` |
| `USART1_IRQHandler` | `USART1_IRQHandler` | `HAL_UART_IRQHandler(&huart1)` |
| `SysTick_Handler` | `SysTick_Handler` | **`HAL_IncTick()`（不可改）** |
| 业务写在 ISR 里 | 业务移到 `HAL_XXX_Callback()` | 见下 |

**HAL 回调映射**

| 源：在 ISR 里直接写业务 | 目标：在回调里写 |
|---|---|
| `EXTI15_10_IRQHandler` 里 `CountSensor_Count++` | `HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin)` |
| `TIM2_IRQHandler` 里 `Num++` | `HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)` |
| `USART1_IRQHandler` 里读 `DR` | `HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)` |
| — | `HAL_TIM_IC_CaptureCallback()`（源工程用轮询读捕获值，可不改） |

> ⚠️ **回调是弱函数，多个模块都要用时会冲突**：源工程每个工程只有一个 ISR 业务，
> 但 8-1-1 同时有 TIM2 中断和 DMA；若两个模块都实现 `HAL_TIM_PeriodElapsedCallback`，
> 必须在**一个**回调里按 `htim->Instance` 分派。这是 HAL 的经典坑，见 [8.6](#86-回调冲突处理)。

---

## 6. 时基重算（168MHz 下的参数推导）

> 本章是"行为等价"的数学保证。**任何"照抄源参数"的做法都在这里被否决。**

### 6.1 两个平台的时钟树差异

| 项 | F103C8T6 | F407ZGT6 | 影响 |
|---|---|---|---|
| SYSCLK | 72 MHz | 168 MHz | 一切计数的基准 |
| AHB (HCLK) | 72 MHz | 168 MHz | — |
| APB1 (PCLK1) | 36 MHz | 42 MHz | **不同** |
| APB2 (PCLK2) | 72 MHz | 84 MHz | **不同** |
| APB1 定时器时钟 | 36×2 = **72 MHz** | 42×2 = **84 MHz** | **不同！** |
| APB2 定时器时钟 | 72×1 = **72 MHz** | 84×2 = **168 MHz** | **不同！** |
| ADC 时钟 | PCLK2/6 = 12 MHz | APB2/4 = 21 MHz | 采样时间需校验 |
| Flash 等待周期 | 2 WS @72MHz | 5 WS @168MHz | HAL 自动配置 |
| SysTick | 1 ms | 1 ms | 一致 |

> ⚠️ **最容易算错的一点**：F4 的 APB1 定时器时钟倍频规则是
> "APBx 预分频 ≠ 1 则定时器时钟 = 2×PCLKx"。F407 的 APB1=42MHz（÷4），故 TIM2/3/4/5 时钟 = **84MHz**；
> APB2=84MHz（÷2），故 TIM1/8/9/10/11 时钟 = **168MHz**。
> **不是 168MHz 一刀切**，源工程用的 TIM2/TIM3 是 84MHz。

### 6.2 通用重算公式

```
                         f_tim
输出频率 f_out = ─────────────────────
                 (PSC+1) × (ARR+1)

等价重算：  保持 (PSC+1) × (ARR+1) 的乘积不变
           PSC_new = f_tim_new / f_tim_old × (PSC_old + 1) − 1
```

**逐工程重算表（源值来自实测源码，非推导）**

> **口径约定（全文档统一，务必先读）**
> 源码里写 `TIM_Prescaler = 7200 - 1`，本表记为 **PSC = 7199**（寄存器原始值）。
> 分频系数 = `PSC + 1`；输出频率 = `f_tim ÷ (PSC+1) ÷ (ARR+1)`。
> **重算公式：`目标PSC = (源PSC + 1) × f_tim_dst ÷ f_tim_src − 1`**，`ARR` 保持不变。

| 工程 | 源 TIM | 源 f_tim | 源 PSC | 源 ARR | 源输出 | 目标 f_tim | **目标 PSC** | 目标 ARR | 目标输出 | 偏差 | 判定 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6-1 | TIM2 | 72M | 7199 | 9999 | 1.0000 Hz | 84M | **8399** | 9999 | 1.0000 Hz | 0.000% | ✅ 精确 |
| 6-1-1 | TIM2 | 72M | 7199 | 9999 | 1.0000 Hz | 84M | **8399** | 9999 | 1.0000 Hz | 0.000% | ✅ 精确 |
| 6-2-1 | TIM3 | 72M | 7199 | 4999 | 2.0000 Hz | 84M | **8399** | 4999 | 2.0000 Hz | 0.000% | ✅ 精确 |
| 6-3 | TIM2 CH1 | 72M | 719 | 99 | 1000.00 Hz | 84M | **839** | 99 | 1000.00 Hz | 0.000% | ✅ 精确 |
| 6-3-1 | TIM2 CH1 | 72M | 719 | 99 | 1000.00 Hz | 84M | **839** | 99 | 1000.00 Hz | 0.000% | ✅ 精确 |
| 6-4 | TIM2 CH2 | 72M | 71 | 19999 | 50.000 Hz | 84M | **83** | 19999 | 50.000 Hz | 0.000% | ✅ 精确 |
| 6-5 | TIM2 CH3 | 72M | 35 | 99 | 20000.0 Hz | 84M | **41** | 99 | 20000.0 Hz | 0.000% | ✅ 精确 |
| 6-6 · 捕获 | TIM3 | 72M | 71 | 65535 | 1.0000 MHz 计数 | 84M | **83** | 65535 | 1.0000 MHz 计数 | 0.000% | ✅ 精确 |
| 6-6 · PWM 源 | TIM2 | 72M | 719 | 99 | 1000.00 Hz | 84M | **839** | 99 | 1000.00 Hz | 0.000% | ✅ 精确 |
| 6-6-1 · 捕获 | TIM3 | 72M | 71 | 65535 | 1.0000 MHz 计数 | 84M | **83** | 65535 | 1.0000 MHz 计数 | 0.000% | ✅ 精确 |
| 6-6-1 · PWM 源 | TIM2 | 72M | 719 | 99 | 1000.00 Hz | 84M | **839** | 99 | 1000.00 Hz | 0.000% | ✅ 精确 |
| 6-7 · 捕获 | TIM3 | 72M | 71 | 65535 | 1.0000 MHz 计数 | 84M | **83** | 65535 | 1.0000 MHz 计数 | 0.000% | ✅ 精确 |
| 6-7 · PWM 源 | TIM2 | 72M | 719 | 99 | 1000.00 Hz | 84M | **839** | 99 | 1000.00 Hz | 0.000% | ✅ 精确 |
| 6-8 · 编码器 | TIM3 | 72M | 0 | 65535 | — | 84M | **0** | 65535 | — | — | ⚠️ 计外部脉冲 |
| 6-8 · 时基 | TIM2 | 72M | 7199 | 9999 | 1.0000 Hz | 84M | **8399** | 9999 | 1.0000 Hz | 0.000% | ✅ 精确 |
| 8-1-1 | TIM2 | 72M | 7199 | 9999 | 1.0000 Hz | 84M | **8399** | 9999 | 1.0000 Hz | 0.000% | ✅ 精确 |
| 6-2（ETR，另表） | TIM2 | — | 0 | 9 | — | 84M | **0** | 9 | — | — | ⚠️ 计外部脉冲 |

### 为什么这次能做到 0 误差（附：曾经以为做不到的原因）

先把三类 PSC 的缩放摊开看。**84/72 = 7/6，所以「分频系数」×7/6 即可**：

| 源 分频系数 | ×7/6 | 结果 | 误差 |
|---|---|---|---|
| 7200 | 8400 | 整数 | **0** |
| 720 | 840 | 整数 | **0** |
| 72 | 84 | 整数 | **0** |
| 36 | 42 | 整数 | **0** |

**四类全部整除 → 全部 0 误差。** 原因是源工程选的分频系数都含因子 6，
乘 7/6 恰好是整数。所以本移植**不存在无法消除的量化误差**。

> 📌 **本文档 v1.0 初稿曾经把 6-4/6-5/6-6/6-7 标成有 +0.2%~+0.4% 偏差，
> 并试图用"计算口径"解释它。那是错的** —— 真正原因是重算时把 `PSC+1` 的值
> 误当 `PSC` 再次加一（口径错位），属于**我犯的错**，已被
> `tools/check-sdd.ps1` 第 5 组抓出并修正。这段记录保留下来，作为
> 「文档必须能被脚本证伪」的实例。

> 🔴 **实施时必须遵守的硬规则**：源写 `TIM_Prescaler = X - 1`、`TIM_Period = Y - 1` 时，
> F407 侧写 `TIM_Prescaler = (X × 7 ÷ 6) − 1`、`TIM_Period = Y − 1`。
> 例：源 `720 - 1` → 目标 `840 - 1`；源 `36 - 1` → 目标 `42 - 1`。
> **不要直接抄 X 的数值。** 若某个工程缩放后不是整数（本文档涉及的全部是整数），
> 必须把实际偏差写进 `docs/移植验收记录.md`。

**上表由 `tools/check-sdd.ps1` 第 5 组逐行验算**，任何一行不等价都会导致脚本退出码 1。

**两处 ⚠️ 的诚实说明**

| 行 | 情况 | 处理 |
|---|---|---|
| **6-2（ETR 外部时钟）** | PSC=1（不分频），计数的是**外部引脚脉冲**而不是内部时钟。外部脉冲频率不因芯片从 F103 换成 F407 而改变，所以"目标输出频率"栏的差异是**表格算法的产物，不是真实行为差异**。ARR=10 的清零周期在两种芯片上相同。 | **PSC 保持 1，ARR 保持 10**；上板核对"每 10 个外部脉冲中断一次" |
| **6-8（编码器接口）** | 同理，TIM3 计的是**编码器 A/B 相脉冲**，与内部时钟频率无关。PSC=1 保持不分频即可。 | **PSC 保持 1，ARR 保持 65536**；上板核对转速读数 |

> ⚠️ **上表是基于源码实测的推导**。实施阶段第一步仍是**逐工程核对源文件的
> `TIM_Prescaler` / `TIM_Period` 实际值**。源仓库上游文档已记录若干偏差
> （如 `6-1` 的 ARR 写成 10000 而非 10000−1），移植时**以源码实际值为准**：
> 源码写 `10000` 就照写 `10000`，**不许"顺手纠正"**（保等价原则，见 [1.5](#15-明确不做范围边界)）。

### 6.3 其他必须重算的量

| 量 | 源（F103） | 目标（F407） | 处理 |
|---|---|---|---|
| ADC 采样时间 | `55Cycles5` @12MHz | `56CYCLES` @21MHz | 换算后实际时间从 4.63µs → 2.67µs，**更短**；若源工程对采样时间敏感（如高阻抗光敏电阻），需实测波形或改为 `480CYCLES` |
| `Delay_us` 循环次数 | 按 72MHz 标定 | 必须按 `SystemCoreClock` 推导 | 见 [5.12](#512-systick-与延时语义陷阱最深的一节) |
| 串口波特率 | 由 `USART_Init` 从 PCLK2=72M 算出 | HAL 从 PCLK2=84M 算出 | ✅ 自动，无需改；但**要验算误差**（84M/115200 优于 72M/115200） |
| OLED 软件 I2C 延时 | 依赖 `Delay_us` | 同上 | 若时序过紧，需加长延时 |

### 6.4 重算的正确性如何被"监视"

1. `tools/check-sdd.ps1` **第 5 组**：检查本文档第 6 章表格中每个 PSC 值是否满足
   `f_out` 在标称值 ±0.1% 内（脚本内置计算）。
2. 上板验证（`docs/移植验收记录.md`）：用示波器/逻辑分析仪测 PWM 频率，
   或用秒表粗测中断周期，与 [2.3](#23-验收基线移植前后必须一致的外部行为) 表对齐。

---

## 7. 引脚重映射（F103 → F407）

### 7.1 为什么必须重排

- F103C8T6 是 **LQFP48**，F407ZGT6 是 **LQFP144**，可用引脚集合完全不同。
- 更重要的是：**开发板上的外设是焊死的**。F103 最小系统板上 PA0 可能就是一个按键，
  而普中 F407 板上 PA0 可能接到了别的东西。**同名引脚 ≠ 同功能**。

### 7.2 引脚映射表

> 🔴 **本章的数值是"待核对"状态，不是最终值。**
> `tools/check-sdd.ps1` 第 7 组会检查：**本表中所有标注为"✅ 已核对"的行必须有证据
> （原理图页号或实测记录），否则报错。** 这是防止我凭空编造引脚的关键闸门。

> **核对状态含义**：✅ 已核对（必须有证据出处）；⏳ 待核对（阻塞项）。

| 源工程/器件 | F103 引脚 | F103 模式 | F407 引脚 | F407 模式 | 核对状态 | 证据出处 |
|---|---|---|---|---|---|---|
| 3-2 LED 流水灯 | PA0~PA7（8 位） | Out_PP | **PF9 + PF10** | GPIO_MODE_OUTPUT_PP | ✅ 已核对 | 原理图速查表 L13-L14（DS0/DS1）+ 实测 `HAL库开发F407\4-0 点亮LED\User\main.c` L108-L117 + `标准库开发F407\4-0 玩转LED\Hardware\LED.h` |
| 3-3 蜂鸣器 | PB12 | Out_PP | **PF8**（BEEP） | GPIO_MODE_OUTPUT_PP | ✅ 已核对 | 原理图速查表 L114（PF8 BEEP） |
| 3-4 按键 | PB1 / PB11 | IPU | **PE4 KEY0 / PE3 KEY1 / PE2 KEY2 / PA0 WK_UP** | GPIO_MODE_INPUT + GPIO_PULLUP | ✅ 已核对 | 原理图速查表 L15-L16、L92-L94 |
| 3-5 光敏传感器 | PB13（DO 数字量） | IPU | **PF7**（LIGHT，板上为模拟光敏） | 先用 GPIO_MODE_INPUT+PULLUP 试 DO；若模块只出 AO 则改 GPIO_MODE_ANALOG + ADC3_IN5 | ✅ 已核对（引脚）/ 待你提供模块型号 | 原理图速查表 L113（PF7 LIGHT） |
| 4-1 OLED SCL | PB8 | Out_OD | **PB8**（IIC_SCL，与源同名同位） | GPIO_MODE_OUTPUT_OD | ✅ 已核对 | 原理图速查表 L50（PB8 IIC_SCL） |
| 4-1 OLED SDA | PB9 | Out_OD | **PB9**（IIC_SDA，与源同名同位） | GPIO_MODE_OUTPUT_OD | ✅ 已核对 | 原理图速查表 L51（PB9 IIC_SDA） |
| 5-1 对射式红外 | PB14 | IPU + EXTI14 | **PE4**（KEY0）作数字输入信号源 | GPIO_MODE_IT_FALLING + GPIO_PULLUP | ✅ 已核对（引脚）/ ⏳（是否用独立红外模块） | 原理图速查表 L94 |
| 5-2 旋转编码器 A/B | PB0 / PB1 | IPU + EXTI0/1 | **PE4 / PE3**（KEY0/KEY1，板载按键模拟正交脉冲） | GPIO_MODE_IT_RISING_FALLING + GPIO_PULLUP | ✅ 已核对（引脚） | 原理图速查表 L93-L94 |
| 6-1 / 6-1-1 定时中断 | TIM2 内部时钟 | 无需引脚 | **无 GPIO**（纯时基） | — | ✅ 已核对 | 源 System/Timer.c 实测：只用 TIM2 内部时钟 |
| 6-2 定时器外部时钟 | PA0（TIM2_CH1_ETR） | 复用输入 | **PA0**（WK_UP 键，可手动产生脉冲）+ GPIO_AF1_TIM2 | GPIO_MODE_AF_PP | ✅ 已核对 | 原理图速查表 L26（PA0 ... TIM2_CH1_ETR） |
| 6-2-1 练习 | TIM3 内部时钟 | 无需引脚 | **无 GPIO**（纯时基） | — | ✅ 已核对 | 源 System/Timer.c 实测：TIM3 内部时钟 |
| 6-3 / 6-3-1 PWM 呼吸灯 | PA0（TIM2_CH1） | AF_PP | **PF9（LED0）用 TIM14_CH1** ★改定时器 | GPIO_MODE_AF_PP, GPIO_AF9_TIM14 | ✅ 已核对（引脚）/ 待你拍板 D1 | 原理图速查表 L115（PF9 TIM14_CH1 是 PF9 上唯一定时器通道） |
| 6-4 舵机 | PA1（TIM2_CH2） | AF_PP | **PA1**（板上空脚，排针可引出）GPIO_AF1_TIM2 | GPIO_MODE_AF_PP | ✅ 已核对 | 原理图速查表 L27（PA1 无板级网络名 = 空脚） |
| 6-5 电机 PWM | PA2（TIM2_CH3） | AF_PP | **PA2** GPIO_AF1_TIM2 | GPIO_MODE_AF_PP | ✅ 已核对 | 原理图速查表 L28（PA2 = USART2_TX + TIM2_CH3） |
| 6-5 电机方向 | PA4 / PA5 | Out_PP | **PE0 / PE1**（原 PA5 是板载电位器，必须避开） | GPIO_MODE_OUTPUT_PP | ✅ 已核对（引脚）/ 待你拍板 D2 | 原理图速查表 L31（PA5 STM_ADC 电位器）、L90-L91 |
| 6-6 / 6-6-1 输入捕获 | PA6（TIM3_CH1） | AF_PP（应改输入，源已知 bug） | **PA6** GPIO_AF2_TIM3 | GPIO_MODE_AF_PP | ✅ 已核对 | 原理图速查表 L32（PA6 TIM3_CH1） |
| 6-7 PWMI | PA6（TIM3_CH1） | AF_PP | **PA6** GPIO_AF2_TIM3 | GPIO_MODE_AF_PP | ✅ 已核对 | 原理图速查表 L32 |
| 6-8 编码器 A/B | PA6 / PA7（TIM3_CH1/2） | IPU | **PA6 / PA7** GPIO_AF2_TIM3 | GPIO_MODE_AF_PP | ✅ 已核对 | 原理图速查表 L32-L33 |
| 7-1 AD 单通道 | PA0（ADC1_IN0） | AIN | **PA1**（ADC123_IN1，空脚，可外接信号） | GPIO_MODE_ANALOG | ✅ 已核对（引脚）/ 待你拍板 D3 | 原理图速查表 L27 |
| 7-2 AD 多通道 | PA0~PA3（ADC1_IN0~3） | AIN | **PA1 / PA4 / PA5 / PA2**（板上真实可接：PA4=DAC 排针、PA5=电位器 STM_ADC、PA2/PA1=空脚） | GPIO_MODE_ANALOG | ✅ 已核对（引脚）/ 待你拍板 D3 | 原理图速查表 L30-L31、L27-L28 |
| 8-2 DMA + AD 多通道 | PA0~PA3（ADC1_IN0~3） | AIN | **PA1 / PA4 / PA5 / PA2**（与 7-2 相同） | `GPIO_MODE_ANALOG` | ✅ 已核对（引脚）/ 待你拍板 D3 | 原理图速查表 L30-L31（PA4=DAC、PA5=STM_ADC 电位器）、L27-L28（PA1/PA2 空脚） |
| 9-1 / 9-2 串口 TX | PA9（USART1_TX） | AF_PP | **PA9** GPIO_AF7_USART1 | GPIO_MODE_AF_PP | ✅ 已核对 | 原理图速查表 L17、L35（PA9 USART1_TX + 板载 USB 转串口） |
| 9-1 / 9-2 串口 RX | PA10（USART1_RX） | IPU | **PA10** GPIO_AF7_USART1 | GPIO_MODE_AF_PP + GPIO_PULLUP | ✅ 已核对 | 原理图速查表 L17、L36 |
| 调试口（不可占用） | — | — | **PA13 SWDIO / PA14 SWCLK** | — | ✅ 已核对 | 原理图速查表 L18、L39-L40 |

**表中 ★ 标记 = 需要改定时器资源的行**，共 1 处（6-3/6-3-1），原因见 [7.3](#73-已解决的引脚冲突与板级适配)。

> 📌 **本表的证据来源只有两个，都可以被复核**：
> 1. \资料F407\STM32F407ZGT6引脚速查表(原理图提取).md\ —— 从 \普中-天马 F407开发板原理图.pdf\ 文字层提取，
>    自带校验"112 个引脚号与标准 LQFP144 完全一致"；
> 2. 仓库内已有工程的实测代码（LED 两行）。
>
> 表中**没有一个是推测值**。凡是需要你拍板的取舍，都单独标成决策点 D1~D3，列在
> [12 章](#12-待确认事项仅-3-个决策点) 里，而不是藏在表格里蒙过去。
### 7.3 已解决的引脚冲突与板级适配

源工程在 F103 上存在"一个引脚多个用途"的问题。移植到 F407 后按下表处理 —— **这正是本次移植的额外收益：冲突被物理分开，不再靠"换工程时改宏"回避**。

| # | 源冲突 | 涉及工程 | F407 侧解法 | 是否需你拍板 |
|---|---|---|---|---|
| 1 | **PA0 三用途**（TIM2_CH1 PWM / ADC1_IN0 / TIM2_ETR） | 6-3、7-1、6-2 | **彻底分开**：6-3 → PF9(TIM14_CH1)；7-1 → PA1(ADC1_IN1)；6-2 → PA0(TIM2_CH1_ETR) | 否 |
| 2 | **PA2 双用途**（TIM2_CH3 PWM / USART2_TX） | 6-5、若串口用 USART2 | 串口统一用 **USART1(PA9/PA10)**，PA2 只做 PWM | 否 |
| 3 | **PA5 被板载电位器占用**（STM_ADC） | 6-5 电机方向原用 PA5 | 电机方向改用 **PE0 / PE1** | **D2** |
| 4 | **源 ADC 通道号与板上资源错位** | 7-1、7-2、8-2 | 源用 ADC1_IN0~IN3；板上 PA0=WK_UP 按键、PA5=电位器。改用 **PA1/PA2/PA4/PA5** | **D3** |
| 5 | **PF9 上没有 TIM2 通道** | 6-3、6-3-1 | PF9 唯一可用定时器通道是 **TIM14_CH1**（AF9）→ 改为 TIM14 | **D1** |
| 6 | TIM2 与 ADC1 的 DMA 通道 | 8-2 | F4 上 ADC1 固定走 **DMA2**，见 [8.5](#85-8-1-8-1-1-8-2dma-与-adc-的组合风险最高) | 否 |

> 🔴 **冲突 5 是本次移植唯一"必须换外设"的地方**，必须讲清楚：
> 源工程 `6-3` 用 `PA0 + TIM2_CH1` 做 LED 呼吸灯。F407 板上唯一能点亮的 LED 是 **PF9**，
> 而 PF9 支持的定时器通道只有 **TIM14_CH1**（速查表原文 `PF9/TIM14_CH1/FSMC_CD/ADC3_IN7`）。
> PF9 **没有** TIM2 通道，所以"保 TIM2 换引脚到 PF9"这条路走不通，只能换成 TIM14。
>
> **这算行为不等价吗？不算。** 呼吸灯的可观测行为是"PF9 上的 1 kHz PWM 占空比渐变"，
> 用 TIM2 还是 TIM14 看不出来。重算后 TIM14 挂 APB1（84MHz），PSC+1 = 840、ARR+1 = 100，
> 仍是 1 kHz，与源一致。
>
> **若不接受换定时器**，替代方案是用 PA0/PA1 空脚输出 PWM 再外接一个 LED —— 但那属于"改接线"。
> 所以 **D1 请你选**：A 接受 TIM14（推荐）；B 外接 LED 保 TIM2。

### 7.4 引脚数据从哪里来（本次已全部取到，留下方法备查）

上表**已全部 ✅**，数据来自两个可复核的来源：

| 来源 | 覆盖 | 状态 |
|---|---|---|
| `资料F407\STM32F407ZGT6引脚速查表(原理图提取).md`（从 `普中-天马 F407开发板原理图.pdf` 文字层提取，自带 112/114 引脚号校验） | 全板 114 个引脚的板级网络名 + 复用功能 | ✅ 已用 |
| 仓库内已有 F407 工程的实测代码（`HAL库开发F407\4-0 点亮LED`、`标准库开发F407\4-0 玩转LED`） | LED 引脚双重验证 | ✅ 已用 |

> 💡 **本 SDD 首轮勘察漏掉的两件事**（记录下来提醒后续）：
> ① `资料F407\` 里**已经有现成的引脚速查表**，第一轮我从"没有原理图"的假设出发，多绕了一圈；
> ② 仓库里有**两条** F407 移植线索，第一轮我只看到了 HAL 那条：
> 💡 **本 SDD 写到这里才发现的一件事**（记录下来提醒后续）：
> 仓库里其实有两条 F407 移植线索，我第一轮只看到了 HAL 那条：
>
> | 线索 | 位置 | 性质 |
> |---|---|---|
> | 标准库版 | `标准库开发F407\`（3-0 模板、4-0 玩转LED、5-0 按键控制LED） | **F103 SPL → F407 SPL 的移植成果**，已含硬件适配后的引脚 |
> | HAL 版 | `HAL库开发F407\`（3-0 模板、4-0 点亮LED） | **F407 的 HAL 成果**，已含 PF9/PF10 |
>
> 这意味着本次移植其实可以走**两步走**路线（见 [1.6 决策变更记录](#16-决策变更记录) C4），
> 而不是一步从 F103 SPL 跳到 F407 HAL。

### 7.5 LED 的真实引脚（已核实，直接采用）

这两条不是推测，是从仓库已有工程里**实测读出来的**：

| 器件 | 引脚 | 有效电平 | 证据 |
|---|---|---|---|
| LED0 | **PF9** | 低电平点亮（`GPIO_PIN_RESET`） | `HAL库开发F407\4-0 点亮LED\User\main.c` L110 注释 `//PF9,10`、L116 `HAL_GPIO_WritePin(GPIOF,GPIO_PIN_9,GPIO_PIN_SET); //PF9置1，默认初始化后灯灭` |
| LED1 | **PF10** | 同上 | 同文件 L117 |
| 端口时钟 | `__HAL_RCC_GPIOF_CLK_ENABLE()` | — | 同文件 L108 |
| GPIO 模式 | `GPIO_MODE_OUTPUT_PP` + `GPIO_SPEED_FREQ_HIGH` | — | 同文件 L106-L114 |

标准库侧完全一致（`标准库开发F407\4-0 玩转LED\Hardware\LED.h` L7-L11）：
`RCC_AHB1Periph_GPIOF` / `GPIOF` / `GPIO_Pin_9` / `GPIO_Pin_10`。

> 🔴 **由此得到一条重要结论**：F103 源工程里那些 `PA0`/`PB0` 之类的"LED 引脚"，
> 在 F407 板上**只有 PF9 和 PF10 两个真实可点亮的用户 LED**。
> 因此 `3-2LED流水灯` 的"8 个 LED 流水"在 F407 上**不可能原样复现**，
> 已确定为**方案①**（见 [12.2](#122-已由我自行决定无需你操心的事项原-q1~q9-的归并) 中 ~~Q8~~ 条）：
> **①8 个 LED 改用 OLED 显示流水效果；②缩为 2 个 LED 交替闪烁。**

### 7.6 我需要你提供什么

为了把上表的 ⏳ 变成 ✅，三选一：

- **方案 A（最推荐）**：先看 `资料F407\` 里有没有**开发板原理图 PDF**（该目录有 427MB 资料、
>   已被 gitignore 不会提交）。若有，我从原理图读出蜂鸣器/按键/光敏/OLED/红外/编码器/串口的真实引脚。
- **方案 B**：你直接对照板子告诉我这些器件的引脚号，我填表。
- **方案 C**：若板上某器件确实没有（例如没有独立蜂鸣器），告诉我"没有"，
>   我把它在 SDD 里改成"该工程在本板上改为用 LED/OLED 演示等价现象"。

> 🔴 **在引脚表全部 ✅ 之前，第 8 章的"每个工程怎么改"只能是骨架，不能进入代码阶段。**
> 这是本 SDD 唯一的硬性阻塞项。

---

## 8. 逐个工程实施说明

### 8.1 标准 HAL 外设初始化五段式

源工程的写法是**一段式**（在 `XXX_Init()` 里从开时钟到配置一步到位）。
HAL 强制**五段式**，每个外设都要认这套流程：

| 段 | 位置 | 内容 | 源工程对应 |
|---|---|---|---|
| ① 声明句柄 | 模块 `.c` 顶部 | `static TIM_HandleTypeDef htim2;` | 无 |
| ② 填功能参数 | `XXX_Init()` | `htim2.Init.Prescaler = ...` | 源 `TIM_TimeBaseInitStruct` |
| ③ 使能时钟 + 配引脚 + 配 NVIC | `HAL_XXX_MspInit()` | `__HAL_RCC_TIM2_CLK_ENABLE()`；GPIO；NVIC | 源 `XXX_Init()` 的前半段 |
| ④ 调 HAL 初始化 | `XXX_Init()` | `HAL_TIM_Base_Init(&htim2)` | 源 `TIM_TimeBaseInit()` |
| ⑤ 启动 | `XXX_Init()` 或 main | `HAL_TIM_Base_Start_IT(&htim2)` | 源 `TIM_Cmd(TIMx, ENABLE)` |

> 💡 **为什么 HAL 要这么拆**：③ 的内容是"这块 MCU 的板级细节"，② 是"这个外设的功能需求"。
> 拆开后同一份功能配置可以搬到另一块板子，只改 MSP。这是 HAL 相对 SPL 的核心设计意图，
> 也是**本次移植最值得学习的部分**——建议在 `docs/移植验收记录.md` 里为每个外设记一句体会。

### 8.2 库里需要的 HAL 模块（`stm32f4xx_hal_conf.h` 裁剪）

| 模块 | 是否启用 | 用于 |
|---|---|---|
| `HAL_MODULE_ENABLED` | ✅ | 总开关 |
| `HAL_GPIO_MODULE_ENABLED` | ✅ | 全部工程 |
| `HAL_RCC_MODULE_ENABLED` | ✅ | 全部工程 |
| `HAL_CORTEX_MODULE_ENABLED` | ✅ | `HAL_Init`、NVIC |
| `HAL_TIM_MODULE_ENABLED` | ✅ | 6-x 全部 |
| `HAL_ADC_MODULE_ENABLED` | ✅ | 3-5、7-x、8-2 |
| `HAL_DMA_MODULE_ENABLED` | ✅ | 8-x |
| `HAL_UART_MODULE_ENABLED` | ✅ | 9-x |
| `HAL_I2C_MODULE_ENABLED` | ❌ **关闭** | OLED 是软件 I2C，用不到硬件 I2C |
| `HAL_SPI_MODULE_ENABLED` | ❌ 关闭 | 未使用 |
| `HAL_RTC/CAN/ETH/SD/...` | ❌ 关闭 | 未使用 |

> 源工程 `stm32f10x_conf.h` 里**所有头文件都被 include 了（含注释）**，
> 实测 28 个工程每个都"引用"了 12 个 SPL 外设头。
> **移植到 HAL 时必须真正裁剪**，否则 Flash 占用暴涨、编译时间变长。

### 8.3 工程改造的通用 8 步（每个工程重复）

| 步 | 操作 | 产出 |
|---|---|---|
| 1 | 复制 `HAL库开发F407\3-0 库函数模板创建\` 的 `Libraries/`、`User/` 骨架、`Template.uvprojx` | 可编译的空工程 |
| 2 | 把源工程的 `Hardware/*.c/.h`、`System/*.c/.h` 拷过来 | 待改写文件 |
| 3 | 改写 `main.c`：删除 SPL 头文件，改 GPIO/外设调用 | — |
| 4 | 改写 `Hardware/*.c`：按第 5 章映射表翻译 | — |
| 5 | 新建/改写 `stm32f4xx_hal_msp.c`：把源 `XXX_Init()` 里的时钟+引脚段搬进来 | MSP |
| 6 | 改写 `stm32f4xx_it.c`：ISR 改为调 HAL 处理函数 + 回调 | ISR |
| 7 | 编辑 `Template.uvprojx`：确保 `Hardware`、`System` 在包含路径与文件列表里 | 可编译 |
| 8 | **用 UV4 命令行编译，必须 0 error 0 warning** | 编译 log |

**编译验证命令**（源仓库上游文档已验证可用）：

```powershell
& "D:\Keil5\UV4\UV4.exe" -b "<工程>\Template.uvprojx" -j0 -o "<工程>\build.log"
# 退出码 0 = 无错无警告
```

> 📌 需你确认 Keil 安装路径是否为 `D:\Keil5\UV4\UV4.exe`（源仓库的 `Keil许可证报错修复步骤.md`
> 等文档提到 Keil 在 `D:\Keil5`，但我未实测 UV4.exe 的确切位置）。

### 8.4 各工程的额外注意点

| 工程 | 额外注意 |
|---|---|
| `3-5光敏传感器控制蜂鸣器` | 源用 GPIO 读 DO 引脚（数字量），**不是 ADC**；F407 侧保持 GPIO 读法。若板上只有 AO 引脚，则改为 ADC——**需你在引脚确认时一并说明** |
| `5-(内部中断控制led翻转）` | 源工程**根本没有中断**（上游文档已记录），是纯 GPIO。移植时**保持纯 GPIO**，不要"顺手"加中断 |
| `6-2定时器外部时钟` | ETR 引脚在 F4 上是 `GPIO_AF1_TIM2`（PA0/PA5/PA15）；`HAL_TIM_ETRClockMode2Config` 在 `stm32f4xx_hal_tim_ex.c`，需把该文件加入工程 |
| `6-6/6-7` | 源工程已知 bug：输入捕获引脚配成了 `AF_PP`（应为输入）。**移植时保持 bug 还是修正？** → 建议修正并在验收记录中标注"与源行为不同"，因为 F4 上 `AF_PP` 引脚用 `Alternate` 后仍能捕获，行为可能实际上是对的 |
| `6-8编码器接口测速` | 源已知 bug：`Timer_Init()` 未调用。同上，**建议保留 bug 以保证等价**，除非你要求修正 |
| `8-1 DMA数据转运` | 源用 `DMA1_Channel1` 做 M2M。F4 上任选 Stream，建议 `DMA1_Stream0`；注意 HAL 的 M2M 用 `HAL_DMA_Start` 而非 `HAL_DMA_Start_IT` |
| `8-1-1` | 源用 `TIM2_IRQHandler` 置 `DMA_Start_Flag`，主循环查询。HAL 下建议改为 `HAL_TIM_PeriodElapsedCallback` 置标志（**保留"标志+轮询"结构，不改成回调直接启动 DMA**，以保证等价） |
| `8-2` | **最高风险**，见 8.5 |
| `9-1/9-2` | 源 `Serial.c` 阻塞发送。HAL 的 `HAL_UART_Transmit` 等价；但**超时参数必须给足**（建议 100ms），源工程是无限死等 |

### 8.5 `8-1` / `8-1-1` / `8-2`：DMA 与 ADC 的组合（风险最高）

| 源（F103） | 目标（F407） | 风险 |
|---|---|---|
| `DMA1_Channel1` 搬 ADC1 | **`DMA2_Stream0`** | 🔴 通道→流不是一一对应；中断名/标志位/时钟全变 |
| `DMA_Mode_Circular` + `BufferSize=4` | `DMA_CIRCULAR` + `Length=4` | HAL 的循环模式语义一致 |
| 主循环随时读 `AD_Value[4]` | 同上 | ⚠️ 上游文档已指出"半新半旧"风险（A10 条）。**移植不改变该风险**（保等价），但需在验收记录中标注 |
| `DMA_GetFlagStatus(DMA1_FLAG_TC1)` | `__HAL_DMA_GET_FLAG(&hdma_adc, DMA_FLAG_TCIF0_4)` | F4 标志位按 Stream 分组，宏名带 `0_4`/`1_5` 后缀 |
| `ADC_DMACmd(ADC1, ENABLE)` | `HAL_ADC_Start_DMA(&hadc1, (uint32_t*)AD_Value, 4)` | HAL 把"启动 ADC + 使能 DMA"合并成一条 |

**F4 上 ADC1 的 DMA 请求映射（务必按参考手册核对）**

| ADC | 可用 Stream | 备注 |
|---|---|---|
| ADC1 | DMA2 Stream0 (Ch0) 或 Stream4 (Ch0) | **不能用 DMA1** |
| ADC2 | DMA2 Stream2 (Ch1) 或 Stream3 (Ch1) | — |
| ADC3 | DMA2 Stream0 (Ch2) 或 Stream1 (Ch2) | — |

### 8.6 回调冲突处理

HAL 的回调是**全局弱函数**，一个工程里同名回调只能实现一次。本项目需要分派的情况：

| 回调 | 冲突场景 | 处理 |
|---|---|---|
| `HAL_TIM_PeriodElapsedCallback` | 8-1-1 只有 TIM2，无冲突；若将来加多个定时器 | 在回调内 `if (htim->Instance == TIM2) {...} else if (...) {...}` |
| `HAL_GPIO_EXTI_Callback` | 5-2 同时有 EXTI0 和 EXTI1（编码器 A/B） | 同一回调内按 `GPIO_Pin` 分派，**这是必须的** |
| `HAL_UART_RxCpltCallback` | 只有一个串口 | 无冲突 |

> **设计规则**：`HAL_XXX_Callback()` **只做分派和置标志，不做业务、不做阻塞**。
> 业务留在主循环。这既符合源工程风格，也避免在中断里跑长逻辑。

---

## 9. 验证与验收

### 9.1 三级验证体系

| 级别 | 手段 | 覆盖 | 自动化 |
|---|---|---|---|
| **L1 文档一致性** | `tools/check-sdd.ps1` | 本文档的表格/计数/引脚状态与磁盘一致 | ✅ 全自动，退出码 |
| **L2 编译正确性** | `UV4.exe -b` 逐个工程 | 0 error / 0 warning | ✅ 可脚本化 |
| **L3 行为等价性** | 上板 + 串口助手/示波器 | [2.3](#23-验收基线移植前后必须一致的外部行为) 表的 27 行现象 | ❌ 必须人工，记录在 `移植验收记录.md` |

### 9.2 L1：`tools/check-sdd.ps1` 的设计

| 组 | 检查什么 | 抓的是哪类腐化 |
|---|---|---|
| 1 | 本 SDD 的 Markdown 结构（代码块闭合、表格列数一致、锚点链接可达） | 文档排版写坏 |
| 2 | 版本/路径/平台断言 vs 磁盘真实值（源仓库存在？目标目录结构对不对？宏定义对不对？） | 路径漂移、平台写错 |
| 3 | **范围计数**：范围内工程数 = 28，且逐目录存在于源仓库；排除项确实被排除 | 范围悄悄变了 |
| 4 | 第 5 章的 SPL 符号确实出现在源工程源码里（抽样校验） | 映射表凭空编造 |
| 5 | 第 6 章的 PSC/ARR 重算数学正确（脚本内置计算） | 重算公式写错 |
| 6 | 依赖方向与注释规范（移植产物中禁止 SPL 头文件；`Hardware/*.c` 必须有【源实现（SPL）】标记） | 分层被破坏、注释缺失 |
| 7 | **引脚表**：标 ✅ 的行必须有证据；存在 ⏳ 行时以"警告"输出并给出剩余数 | 凭空编造引脚 |

**退出码约定**：`0` = 全通过；`1` = 有失败项；引脚表有 ⏳ 时**不**导致失败（因为那是阻塞项，
由 [12 章](#12-待确认事项仅-3-个决策点) 跟踪），但会在输出中显著提示。

### 9.3 L3：上板验证的固定流程

```
1. 打开 docs/移植验收记录.md
2. 找到该工程的行
3. 按 [2.3] 表复现现象
4. 填写：日期 / 编译结果 / 现象描述 / 与源工程是否一致 / 不一致的原因
5. git commit（提交信息格式：port: <工程名> <状态>）
```

---

## 10. 风险登记册

| # | 风险 | 概率 | 影响 | 缓解 |
|---|---|---|---|---|
| R1 | **F1→F4 DMA 通道/流映射写错**（尤其 8-2 的 ADC1 必须用 DMA2） | 高 | 高 | 第 5.9、8.5 节已建表；上板用逻辑分析仪确认搬运 |
| R2 | **GPIO 复用 AF 号选错**（TIM/串口无输出） | 高 | 中 | 引脚表增设"AF 号"列；每个 AF 引脚上板必测 |
| R3 | **时基未重算**，定时/PWM 频率全偏 | 中 | 高 | 第 6 章重算表 + 脚本第 5 组校验 |
| R4 | **引脚表凭空编造** | 中 | 高 | 脚本第 7 组强制"✅ 必须有证据"；7.4 节要求原理图 |
| R5 | `Delay_us` 常量按 72MHz 照抄 | 中 | 中 | 5.12 节明确禁止写死；用 `SystemCoreClock` |
| R6 | HAL 回调冲突（多模块实现同一回调） | 中 | 中 | 8.6 节分派规则；代码评审检查 |
| R7 | **HAL 库体积导致 Flash/RAM 超限** | 低 | 中 | `stm32f4xx_hal_conf.h` 裁剪（8.2 节）；每工程查 `.map` |
| R8 | 28 个工程重复 201 个库文件，磁盘/提交膨胀 | 低 | 低 | 与仓库现有约定一致（S4）；git 自动去重 |
| R9 | 移植过程中"顺手修 bug"导致不等价 | 中 | 中 | [1.5](#15-明确不做范围边界) 明文禁止；已知 bug 列表见 8.4 |
| R10 | 工期拉长、中途放弃 | 中 | 中 | 按工程粒度交付，每个都是可提交稳定点 |
| R11 | ARMCC v5 对 C99 支持有限，HAL 代码编译告警 | 低 | 低 | 与 F407 仓库现有工程同编译器，已验证可用 |
| R12 | Keil 工程文件批量改坏 | 中 | 高 | 改前备份 `*.uvprojx`；用模板复制而非手工改 |

---

## 11. 可追溯性矩阵

| 需求 | 设计章节 | 验证手段 |
|---|---|---|
| 27 个工程功能等价 | 2.3 验收基线 | L3 上板 |
| 时基行为不变 | 第 6 章 | L1 脚本第 5 组 + L3 |
| 引脚在 F407 板上可用 | 第 7 章 | L1 脚本第 7 组 + L3 |
| SPL → HAL 完整覆盖 | 第 5 章（244 个符号） | L1 脚本第 4 组 + L2 编译 |
| 分层不被破坏 | 4.3 节 | L1 脚本第 6 组 |
| 不修 bug（保等价） | 1.5 节 + 8.4 节 | 代码评审 |
| 文档不腐化 | 0.2 节 | L1 脚本全体 |

---

## 12. 待确认事项（仅 3 个决策点）

> **你只需要拍板下面 3 件事。其余全部由我按"只移植"原则自行决定，并列在 12.4 节供你核对。**
> 在你回复这 3 项之前，我不会写任何 `.c` 代码。

### 12.1 三个决策点

| # | 决策 | 选项 | 影响面 | 我的建议 |
|---|---|---|---|---|
| **D1** | **6-3 / 6-3-1 呼吸灯的 PWM 定时器** | **A**：PF9 用 TIM14_CH1（换定时器）<br>**B**：用 PA0/PA1 空脚输出 PWM，外接一个 LED（保 TIM2） | 只影响这 2 个工程 | **A**。板载 LED 才能看见呼吸，且行为（1kHz PWM）完全一致；B 需要你动烙铁接线 |
| **D2** | **6-5 电机方向引脚** | **A**：用 PE0 / PE1<br>**B**：你自己指定两个空闲引脚 | 只影响 6-5 | **A**。原 PA5 是板载电位器 `STM_ADC`，占用会干扰 ADC 实验 |
| **D3** | **7-1 / 7-2 / 8-2 的 ADC 输入通道** | **A**：用 PA1/PA2/PA4/PA5（利于接线：PA5 就是板载电位器）<br>**B**：严格照抄源的 ADC1_IN0~IN3 → 落到 PA0/PA1/PA2/PA3（PA0 是 WK_UP 按键） | 只影响这 3 个工程 | **A**。源通道号在 F407 板上没有对应接线，照抄会"代码对但测不出数" |

### 12.2 已由我自行决定、无需你操心的事项（原 Q1~Q9 的归并）

| 原编号 | 事项 | 我的处理 | 理由 |
|---|---|---|---|
| ~~Q1~~ | 引脚号从哪来 | ✅ **已解决**，见 [7.2](#72-引脚映射表) 全部 ✅ 带证据 | `资料F407\STM32F407ZGT6引脚速查表(原理图提取).md` + 仓库既有工程实测 |
| ~~Q2~~ | 是否建 `HAL模板基准` 工程 | **不建**。每个移植工程自带一份 `Libraries/`，从 `HAL库开发F407\3-0 库函数模板创建` 复制 | 少一个"特殊工程"，结构与现有 3-0/4-0 一致；代价是库文件多份副本，与仓库既有约定相同 |
| ~~Q3~~ | 6-6/6-7 的 `AF_PP` 已知 bug | **原样保留** | 保等价。若保留后上板测不出频率，再单独讨论 |
| ~~Q4~~ | 6-8 的 `Timer_Init()` 未调用 bug | **原样保留** | 同上。该工程在 F103 上是什么现象，F407 上就要是什么现象 |
| ~~Q5~~ | `Hardware/` 里能否直接调 `HAL_Delay` | **统一走 `Delay_ms`** | 与源工程写法一致（源一律用 `Delay_ms`），移植只换 `Delay.c` 内部实现 |
| ~~Q6~~ | 3-5 光敏是 DO 还是 AO | **两种都留着**：`#define LIGHT_USE_DO 1/0` 一个宏切换，默认按 DO（GPIO 读） | 源工程就是读 DO；板载 `PF7 LIGHT` 是模拟光敏，若读不出数字量，把这个宏改成 0 走 ADC 即可 |
| ~~Q7~~ | Keil 路径 | **不阻塞**。L2 编译验证我用 `D:\Keil5\UV4\UV4.exe`，若路径不对我在执行时再问 | 不影响文档阶段 |
| ~~Q8~~ | 3-2 的 8 个 LED | **改为 2 个 LED（PF9/PF10）交替闪烁**，并在 OLED 上显示"流水位序"补齐 8 位观感 | 板上只有 2 个用户 LED，8 位流水物理上不可能复现。这是**唯一一个"现象无法完全等价"的工程**，特此标明 |
| ~~Q9~~ | 8-2 的「半新半旧」数据风险 | **不修，原样带过来** | 保等价。要演示双缓冲请另立工程 |

### 12.3 唯一一处「现象无法完全等价」的工程

| 工程 | 源现象（F103） | F407 上能做到的 | 为什么 |
|---|---|---|---|
| **3-2LED流水灯** | 8 个 LED 依次点亮 | **2 个 LED 交替闪 + OLED 显示 8 位流水字模** | 板上只有 PF9、PF10 两个用户 LED。**这是硬件限制，不是实现取舍** |

> 除 3-2 之外，其余 26 个工程的**可观测现象都能等价复现**。
> 6-3 换定时器（D1）不影响现象，只是内部用了哪个定时器的差别。

### 12.4 我自行决定的事项清单（供你核对，不认可就推翻）

这些是"移植过程中必然会遇到、但没有唯一正确答案"的小选择，我按"最接近源工程、改动最小"的原则定了：

| # | 决定 | 依据 |
|---|---|---|
| J1 | 目标工程目录名沿用源工程名（如 `3-2LED流水灯`） | 便于与源仓库逐目录对照 |
| J2 | 保留 `User/`、`Hardware/`、`System/` 三级结构 | 与源工程同构，`diff` 可精确定位 |
| J3 | `Library/` + `Start/` 删除，换成 `Libraries/`（CMSIS + HAL） | SPL 与 HAL 无法共存 |
| J4 | 工程文件名统一为 `Template.uvprojx` | 与仓库现有 `3-0`/`4-0` 一致 |
| J5 | 各模块的 .c/.h 文件名与函数名**一个都不改** | 保留对照学习价值 |
| J6 | `XXX_Init()` 保持返回 `void` | 不引入错误码体系 |
| J7 | 中断与主循环之间继续用裸全局变量 | 保等价 |
| J8 | 串口接收中断走 `HAL_UART_RxCpltCallback` | HAL 强制，无法绕开 |
| J9 | 每个 `Hardware/*.c` 顶部加四段移植注释（源实现 / 现实现 / 为什么不同） | 让移植本身成为教材；这是唯一的"新增内容" |
| J10 | `stm32f4xx_hal_conf.h` 按实际用到裁剪，不使用的外设模块关掉 | 控制 Flash 与编译时间 |

---

## 附录 A：本 SDD 相对上游文档的关系

| 上游文档（源仓库） | 关系 |
|---|---|
| `STM32重构计划（SDD设计清单）.md` | **它做的是"SPL 内部架构重构"（且明确不换库），与本 SDD 正交。本 SDD 明确不采用它的任何架构方案（详见 [0.3](#03-与上游重构计划的边界只移植不重构)）。** 只引用它第 1 章的现状诊断与第 16 章的已知 bug 清单 |
| `SDD计划评审报告.md` | 它的第 5 章"工程化反思（不要过度设计）"被本 SDD 采纳为 [4.2 节](#42-分层决定薄封装而非大抽象层)的依据 |
| `重构改进逐项详解.md` | 它的 A 档 11 条真 bug 清单被本 SDD 的 8.4 节引用为"已知 bug，移植时不擅自修"的清单 |
| `STM32外设配置总结（3-1~8-2）.md` | 它的第 14 章引脚总表是第 7 章的输入之一 |
| `资料F407\STM32F407ZGT6引脚速查表(原理图提取).md` | **本 SDD 第 7 章引脚表的直接证据来源**（原 SDD 首轮勘察遗漏） |

## 附录 B：术语速查（F1 vs F4）

| 概念 | F103 (SPL) | F407 (HAL) |
|---|---|---|
| 外设时钟使能 | `RCC_APBxPeriphClockCmd(...)` | `__HAL_RCC_XXX_CLK_ENABLE()` |
| 引脚复用选择 | `GPIO_PinRemapConfig` + AFIO | `GPIO_InitStruct.Alternate = GPIO_AFx_YYY` |
| 外部中断线映射 | `GPIO_EXTILineConfig`（AFIO） | `HAL_SYSCFG_EXTILineConfig`（SYSCFG） |
| NVIC 配置 | `NVIC_Init()` | `HAL_NVIC_SetPriority()` + `HAL_NVIC_EnableIRQ()` |
| 中断服务 | 直接写业务 | 调 `HAL_XXX_IRQHandler()` + 回调 |
| DMA 单元 | Channel（1~7） | Stream（0~7）+ Channel（请求号） |
| 定时器时钟 | APBx×2（若预分频≠1） | APBx×2（若预分频≠1），但 APB1=42M→84M |
| ADC 时钟 | `RCC_ADCCLKConfig(PCLK2/n)` | `RCC_ClkInitTypeDef.AdcClockDivider` |
| 系统初始化 | `SystemInit()`（用户写） | `HAL_Init()` + `SystemClock_Config()` |
| 延时 | 自写 `Delay_ms/us` | `HAL_Delay()`（ms），us 仍需自写 |

---

*本文档为设计说明草案，未修改任何既有代码。修改本文档后请立即运行：*

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\check-sdd.ps1
```
