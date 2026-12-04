# AGENTS.md — 仓库定位与约定

> 本文件供 AI 编码 Agent（DeepSeek Harness / Claude Code / Cursor / Codex 等）自动读取。
> 目的：任何 Agent 在本工作区启动时，无需询问用户即可知道这是哪个仓库、远程在哪里、什么该提交。

## 1. 仓库身份（请直接使用，不要向用户重复询问）

| 项目 | 值 |
| --- | --- |
| 本地绝对路径 | `D:\UserData\zhuomian\STM32F407` |
| Gitee 远程（SSH） | `git@gitee.com:lin-jiecheng/stm32f407xuexi.git` |
| Gitee 远程（HTTPS） | `https://gitee.com/lin-jiecheng/stm32f407xuexi.git` |
| Gitee 网页 | https://gitee.com/lin-jiecheng/stm32f407xuexi |
| Git 远程名 | `origin` |
| 默认分支 | `main` |
| 仓库所有者 | `lin-jiecheng`（LJC），邮箱 `3216418668@qq.com` |

其他 Agent 若要操作本仓库，**直接在 `D:\UserData\zhuomian\STM32F407` 里执行 git 命令即可**，
不要再去 `D:\UserData\zhuomian` 或其他上级目录搜索。

## 2. 项目性质

个人 STM32F407（普中/天马 F407 开发板，STM32F407ZGT6）学习仓库，包含：
寄存器版、标准外设库（StdPeriph）版与 STM32Cube HAL 库版例程，使用 Keil MDK5 开发。

```
STM32F407/
├─ 1-0 寄存器模板创建/          Keil 工程：寄存器版模板（Template.uvprojx）
├─ 2-0 寄存器点亮LED/           Keil 工程：寄存器版点灯
├─ 标准库开发F407/
│  ├─ 3-0 库函数模板创建/       Keil 工程：标准库模板（含 Libraries/ 库副本）
│  ├─ 4-0 玩转LED/              Keil 工程：用自写的 Hardware/LED.c 驱动点灯
│  └─ 5-0 按键控制LED/          Keil 工程：按键控制（按键代码尚未开始写，现为 4-0 的副本）
├─ HAL库开发F407/
│  ├─ 3-0 库函数模板创建/       Keil 工程：HAL 库模板（Libraries/ 取自 STM32Cube_FW_F4_V1.25.0）
│  └─ 4-0 点亮LED/              Keil 工程：HAL 库点灯
├─ HAL+CubeMX开发STM32/         CubeMX 生成的 8 个 HAL 工程（结构见下）
│  ├─ 1-0 点亮LED/
│  ├─ 1-1 LED流水灯/
│  ├─ 2-1 按键控制LED/
│  ├─ 2-2 蜂鸣器/
│  ├─ 2-3 PWM控制蜂鸣器/
│  ├─ 3-1 外部中断控制LED/
│  ├─ 4-1 USART串口控制LED/
│  └─ 7-1 光敏电阻控制蜂鸣器ADC实现/
├─ AI开发F407/                  【AI 开发模板】全局提示词 + 编号实验（见第 11 节）
│  ├─ AGENTS.md                 AI 会话入口，指向模板指南
│  ├─ STM32skill更新模版指南/    全局提示词、Skill 更新提示词、错误日志
│  ├─ 实验/                     编号实验工程（00-LED点亮/main/…）
│  └─ 实验内容讲解/              实验讲解文档
├─ _LED扫描测试/main.c          单文件练习代码
├─ F407博客参考板书/            教学素材（部分入库，见第 3 节第 5 条）
│  ├─ 图形化教程/               PID / I2C / TIM / USART / 嵌入式C语言 图解教程（HTML）
│  ├─ 图形化参考图片/           参考图片
│  └─ 文档/                     SDD 设计与验收文档（见第 8 节）
├─ 资料F407/                    【不提交】427MB 开发板 PDF/CHM 资料（内含引脚速查表与原理图）
├─ STM32F4xx_DSP_StdPeriph_Lib_V1.5.1/  【不提交】269MB ST 官方库完整发行包
├─ tools/check-docs.ps1         仓库文档自检脚本（见第 5 节）
├─ tools/check-sdd.ps1          SDD 文档监视脚本（见第 8 节）
├─ .gitignore                   Keil + 大文件 忽略规则
└─ .gitattributes               Windows/Keil 换行符保护
```

每个工程的源码在 `User/`，库在 `Libraries/`，自己写的驱动放在 `Hardware/`
（如 `Hardware/LED.c`、`Hardware/LED.h`），工程文件是 `Template.uvprojx`。
`Obj/`、`DebugConfig/`、`*.uvoptx`、`*.uvguix.*` 是编译产物和个人配置，**永远不要提交**。

`HAL+CubeMX开发STM32/` 下的布局不同，是 CubeMX 生成的标准结构：
每个工程目录下只有一个 `main/`，里面是 `Core/`（应用代码）、`Drivers/`（ST HAL + CMSIS）、
`Hardware/`（自写驱动，可能为空）、`MDK-ARM/`（Keil 工程与编译产物）、`.mxproject` 和 `<工程名>.ioc`。
`.ioc` 与 `.mxproject` 是 CubeMX 的工程定义（引脚/时钟/外设配置都在里面），**必须提交**，
否则无法重新生成工程。`MDK-ARM/` 里的 `.uvprojx` 要提交，其余编译产物由 `.gitignore` 排除。

## 3. 明确不提交的内容（用户已确认）

1. `/资料F407/` —— 第三方资料，且 3 个 PDF 单个超过 Gitee 100MB 单文件上限，无法推送。
2. `/STM32F4xx_DSP_StdPeriph_Lib_V1.5.1/` —— ST 官方完整发行包，官网可下载；工程内已有精简副本。
3. Keil 编译产物与个人界面/调试配置（见 `.gitignore`）。
4. 手工备份文件（`*.bak`、`*.bak_gbk`、`*.orig`、`*~` 等）—— git 历史已经承担了备份职责。
5. `/F407博客参考板书/` —— **部分入库**：只放行 `图形化教程/`、`图形化参考图片/`、`文档/`；`存档/`（保存的 CSDN 网页快照，约 20 MB）、`.arts/`、`.codeartsdoer/`、`.security/` 继续忽略。

> 本地这几个目录**仍然存在于磁盘上**，只是被 git 忽略。不要删除它们。

## 4. 常用命令

```powershell
cd D:\UserData\zhuomian\STM32F407
git status
git add -A
git commit -m "说明"
git push origin main
```

### 故障排查：`couldn't create signal pipe, Win32 error 5`

Git 自带的 cygwin `ssh.exe` 在受限沙箱中可能无法创建信号管道，
导致 `git push` / `git ls-remote` 报此错并提示 "Could not read from remote repository"。
本仓库**已配置**为使用 Windows 自带 OpenSSH（写入 `.git/config`）：

```powershell
git config --local core.sshCommand 'C:/Windows/System32/OpenSSH/ssh.exe'
```

所以在本机直接 `git push origin main` 即可。注意该配置**不会随克隆传播**：
在别处新克隆的仓库若遇到同样报错，重新执行上面这条命令，
或临时设置 `$env:GIT_SSH_COMMAND = 'C:/Windows/System32/OpenSSH/ssh.exe'`。

## 5. 文档自检（改完文档/结构请运行）

文档一旦写下就再没人验证，是文档腐化的根因。`tools/check-docs.ps1` 把本文里的"断言"
变成可执行检查，逐条与仓库真实状态比对，任何一处漂移都以退出码 1 报告出来。

**本机只装了 Windows PowerShell 5.1，没有 PowerShell 7**，所以命令用 `powershell` 而不是 `pwsh`：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\check-docs.ps1
```

退出码 0 = 全部通过，1 = 有不合规项。六组检查各自抓一类腐化：

| 组 | 检查什么 | 抓的是哪类腐化 |
| --- | --- | --- |
| 1 文档规范 | Markdown 代码块闭合、表格列数、相对链接、标题层级 | 排版写坏了没人发现 |
| 2 身份事实 | 第 1 节的路径 / 远程地址 / 分支 vs 真实 git 状态 | 改过远程名、换过目录 |
| 3 排除清单 | 文档说"不提交"的目录确实被忽略；且无 `git add -f` 强推 | 该忽略的漏了、或强行提交了 |
| 4 结构树 | 真实顶层目录与 Keil 工程都在第 2 节登记过 | 新增例程忘了同步文档 |
| 5 卫生与可移植 | 超大文件、编译产物误入库、写死本机绝对路径 | 换台机器就编译不了 |
| 6 编码一致 | 所有文本文件必须 ASCII 或 UTF-8；`.ps1` 含中文必须带 UTF-8 BOM | 中文注释变乱码、脚本语法报错 |

已启用 git 钩子，**每次 `git commit` 前自动跑一遍**，不通过就拒绝提交
（确实要跳过时用 `git commit --no-verify`；想彻底关掉就删掉 `.git/hooks/pre-commit`）。

## 6. 已知工程欠账（确认过，属于有意取舍）

以下是自检时确认为真、但**故意暂不修改**的问题。记录在案是为了避免它们被当成"新发现的 bug"
反复排查，也避免有人"顺手"改出一个大 diff：

| 欠账 | 现状 | 为什么暂不改 |
| --- | --- | --- |
| `_LED扫描测试/main.c` 是孤立文件 | 不属于任何 Keil 工程，没有任何 `Template.uvprojx` 引用它 | 当作草稿本即可；但要记得它不会被编译，也不会被验证 |
| 各工程各自存一份 `Libraries/` 副本 | 标准库三工程各 82 个文件（三者逐字节相同）；HAL 两工程各 201 个文件（取自 STM32Cube_FW_F4_V1.25.0） | git 只存一份（自动去重），代价仅是工作区重复；改成共享目录要动 Keil 工程的相对路径，风险大于收益 |
| `keilkilll.bat` 重复 7 份 | 7 个工程目录下逐字节相同 | 模板自带的清理脚本，删任何一份都可能让对应工程少个工具 |
| 没有 LICENSE / 第三方声明 | 仓库内含 ST 的 StdPeriph 驱动与 ARM 的 CMSIS 源码 | 补 LICENSE 要先确认你对自己代码的授权意图，不适合替你做主 |

另外 `.uvprojx` 工程文件本身**全部使用相对路径**，已确认可移植，这是刻意保持的，不要改成绝对路径。

## 7. 文本编码约定（2026-10-10 全仓统一为 UTF-8）

**所有文本文件一律 UTF-8（不带 BOM）。`.ps1` 是唯一例外：含中文时必须带 UTF-8 BOM。**
新增文件不合规会被第 6 组自检和 pre-commit 钩子拦下。

### 这件事解决的是什么

2026-10-10 之前仓库里同时存在三种编码，在按 UTF-8 读的编辑器里都显示为乱码：

| 来源 | 真实编码 | 乱码长相 |
| --- | --- | --- |
| 普中模板的中文注释 | GBK/ANSI | `main.c`、`keilkilll.bat` 全篇乱码 |
| ST 官方库里的排版字符 | 裸 CP1252 字节（`0x91` `0x92` `0xB5`） | `don抰 care`、`97.52祍`、`peripheral抯` |
| 普中改过的 ST 文件 | 同一文件内 CP1252 + UTF-8 + GBK 混用 | 逐行表现不同 |

原策略是"冻结存量"，在 `tools/check-docs.ps1` 顶部的 `KnownNonUtf8` 里登记了 14 个豁免文件。
现已把 30 个文件就地转成 UTF-8（逐行判定编码，混合编码文件逐行转换，文字内容一字未改），
该清单清空，机制保留备用。注意那 6 个 HAL 库文件里的排版字符本来就和 ST 官方发行包
逐字节相同 —— 是 ST 自己混用编码，不是本地改坏的。

### 为什么不用 BOM

ST 与 ARM 官方发行的 12000 多个 `.c/.h` 里**没有一个带 BOM**，跟随官方惯例不带 BOM。
`.ps1` 之所以例外，是因为 Windows PowerShell 5.1 在没有 BOM 时会按系统 ANSI 读脚本，
中文会乱码，甚至破坏引号配对导致语法报错。

### Keil 侧必须配套设置（乱码的真正元凶）

编辑器编码是**全局设置**，不在工程文件里。µVision 依据 `D:\Keil5\UV4\global.prop`
里的 `code.page` 决定按什么编码读源码：`65001` = UTF-8，`936` = GBK(ANSI)。

> **踩过的坑（2026-10-10 排查）**：装第三方配色主题会覆盖 `global.prop`，把 `code.page`
> 一并写成 `65001`。Keil 于是拿 UTF-8 去解当时的 GBK 文件，整个工程显示成乱码 ——
> 而文件本身一个字节都没坏。同一文件里的 `character.set` 也被改成了 `204`
> （RUSSIAN_CHARSET），中文用户的常规值是 `134`。

换主题或重装 Keil 后，请确认 `Edit → Configuration → Editor → Encoding` 是
`Encode in UTF-8`，与本仓库的 UTF-8 约定保持一致。

## 8. F103 → F407 HAL 移植工程（进行中）

这是一个**独立于既有例程的长期工程**：把另一个仓库
`D:\UserData\zhuomian\STM32Project`（STM32F103C8T6 + 标准外设库，远程 `stm32-learning-repository`）
里 **27 个**已跑通的工程，移植到本仓库的 F407ZGT6 + HAL 上。

| 项 | 值 |
| --- | --- |
| 设计文档 | `F407博客参考板书/文档/SDD-F103-SPL到F407-HAL移植.md` |
| 验收记录 | `F407博客参考板书/文档/移植验收记录.md`（空白模板，实施阶段逐行填写） |
| 监视脚本 | `tools/check-sdd.ps1` |
| 目标目录 | `HAL库开发F407\<源工程同名目录>\` |
| 不迁移 | `3-1LED闪烁`(2 个)、`5-1（综合测试）`、`3-（…）综合`(3 个)、`1-0~1-9` 作业(10 个)、算法 PID(3 个)、`2-1 模板` |

```powershell
# 改完 SDD 文档后必须跑（退出码 0 = 通过）
powershell -NoProfile -ExecutionPolicy Bypass -File tools\check-sdd.ps1
```

`check-sdd.ps1` 共 8 组检查，其中两组是本工程特有的硬约束：

| 组 | 检查什么 |
| --- | --- |
| 7 | 引脚表每行标 ✅ 必须有证据出处；第 12 章决策点**恰好 3 个** |
| 8 | **「只移植不重构」**：禁止把上游 `STM32重构计划（SDD设计清单）.md` 的产物（`00_common/`、`svc_*`、`drv_*`、`dev_*`）写成"要做" |

## 9. 本移植工程的铁律（用户明确要求，不要违背）

1. **只换库，不重构架构。** 不建共享层、不引错误码体系、不做事件队列。
2. **文件名、函数名、变量名一个都不改。** 保留 `LED.c`/`Key.c`/`OLED.c` 原名原函数名，
   这样 F103 版与 F407 版可以逐文件对照，本身就是 HAL 教材。
3. **已知 bug 原样保留**（如 6-6 的 `AF_PP`、6-8 的 `Timer_Init()` 未调用），
   移植只保证"行为等价"，不顺手修 bug。
4. **只改四类东西**：库替换、库调用翻译、时基重算（72→168MHz）、引脚适配。
   除此之外的 diff 都属于夹带。

> 引脚数据的权威来源：`资料F407\STM32F407ZGT6引脚速查表(原理图提取).md`
> （从 `普中-天马 F407开发板原理图.pdf` 提取，含全板 114 引脚与板级网络名）。
> 板载常用：LED0=PF9、LED1=PF10、BEEP=PF8、LIGHT=PF7、KEY0/1/2=PE4/PE3/PE2、
> WK_UP=PA0、OLED(IIC)=PB8/PB9、USART1=PA9/PA10、电位器=PA5。

## 10. 定时自动提交（HAL+CubeMX开发STM32）

用户要求：每天固定时间把 `HAL+CubeMX开发STM32/` 下的代码自动备份到 Gitee。

| 项 | 值 |
| --- | --- |
| 脚本 | `tools/auto-commit-hal.ps1` |
| 计划任务名 | `STM32F407-HAL-AutoCommit`（Windows 任务计划程序） |
| 触发 | **每天 18:05**，开机/唤醒后补跑（StartWhenAvailable） |
| 日志 | `tools/logs/auto-commit-<yyyyMMdd-HHmmss>.log`（已被 `.gitignore` 排除） |
| 提交范围 | **仅** `HAL+CubeMX开发STM32/`，仓库里其它改动一律不碰 |
| 无改动时 | 直接退出，不产生空提交 |

```powershell
# 试运行：只列出会提交哪些文件，不写索引
powershell -NoProfile -ExecutionPolicy Bypass -File tools\auto-commit-hal.ps1 -DryRun

# 手动真正执行一次
powershell -NoProfile -ExecutionPolicy Bypass -File tools\auto-commit-hal.ps1

# 查看任务状态 / 下次运行时间
Get-ScheduledTask -TaskName 'STM32F407-HAL-AutoCommit'
(Get-ScheduledTaskInfo -TaskName 'STM32F407-HAL-AutoCommit').NextRunTime

# 不再需要时删除
Unregister-ScheduledTask -TaskName 'STM32F407-HAL-AutoCommit' -Confirm:$false
```

两个刻意的设计决定：

1. **提交时用 `--no-verify` 跳过 pre-commit 的文档自检。** 自动任务的职责只是备份代码，
   不该因为「AGENTS.md 少登记了一个新工程」就静默失败、让用户误以为代码已经备份。
   文档同步仍是人工的事，自检在手动提交时照常生效。
2. **排除规则全部交给 `.gitignore`，脚本里不硬编码清单。** 这样将来新增工程目录时规则自动生效；
   想确认到底会提交什么，随时跑 `-DryRun`。历史上靠这一条挡掉了 `MDK-ARM/` 下 29.5 MB 的
   编译产物和 `.vs/` 里的 Visual Studio 缓存。

## 11. AI 开发模板（AI开发F407）

`AI开发F407/` 是正式用 AI 开发 STM32 的模板目录，与上面各例程互不影响。

| 项 | 值 |
| --- | --- |
| 会话入口 | `AI开发F407/AGENTS.md` |
| 全局提示词 | `AI开发F407/STM32skill更新模版指南/AGENTS.md` |
| Skill 更新规则 | `AI开发F407/STM32skill更新模版指南/SKILL.md` |
| 错误日志 | `AI开发F407/STM32skill更新模版指南/错误日志.md` |
| 实验目录 | `AI开发F407/实验/NN-实验名/main/`（首个：`00-LED点亮`） |
| 开发方式 | STM32CubeMX + VSCode + Keil MDK5 + HAL（FW_F4 V1.28.3） |

约定：每个实验一个 CubeMX 工程，自写驱动放 `main/Hardware/`，业务只写 USER CODE 区；
需求不明确必须先向用户提问；踩坑先记错误日志，同类问题第 2 次升级为全局规则。

