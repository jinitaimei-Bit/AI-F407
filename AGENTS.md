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
寄存器版例程与标准外设库（StdPeriph）版例程，使用 Keil MDK5 开发。

```
STM32F407/
├─ 1-0 寄存器模板创建/          Keil 工程：寄存器版模板（Template.uvprojx）
├─ 2-0 寄存器点亮LED/           Keil 工程：寄存器版点灯
├─ 标准库开发F407/
│  ├─ 3-0 库函数模板创建/       Keil 工程：标准库模板（含 Libraries/ 库副本）
│  ├─ 4-0 玩转LED/              Keil 工程：用自写的 Hardware/LED.c 驱动点灯
│  └─ 5-0 按键控制LED/          Keil 工程：按键控制（按键代码尚未开始写，现为 4-0 的副本）
├─ _LED扫描测试/main.c          单文件练习代码
├─ 资料F407/                    【不提交】427MB 开发板 PDF/CHM 资料
├─ STM32F4xx_DSP_StdPeriph_Lib_V1.5.1/  【不提交】269MB ST 官方库完整发行包
├─ tools/check-docs.ps1         文档自检脚本（见第 5 节）
├─ .gitignore                   Keil + 大文件 忽略规则
└─ .gitattributes               Windows/Keil 换行符保护
```

每个工程的源码在 `User/`，库在 `Libraries/`，自己写的驱动放在 `Hardware/`
（如 `Hardware/LED.c`、`Hardware/LED.h`），工程文件是 `Template.uvprojx`。
`Obj/`、`DebugConfig/`、`*.uvoptx`、`*.uvguix.*` 是编译产物和个人配置，**永远不要提交**。

## 3. 明确不提交的内容（用户已确认）

1. `/资料F407/` —— 第三方资料，且 3 个 PDF 单个超过 Gitee 100MB 单文件上限，无法推送。
2. `/STM32F4xx_DSP_StdPeriph_Lib_V1.5.1/` —— ST 官方完整发行包，官网可下载；工程内已有精简副本。
3. Keil 编译产物与个人界面/调试配置（见 `.gitignore`）。
4. 手工备份文件（`*.bak`、`*.bak_gbk`、`*.orig`、`*~` 等）—— git 历史已经承担了备份职责。

> 本地这两个目录**仍然存在于磁盘上**，只是被 git 忽略。不要删除它们。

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
| 6 编码一致 | 新文件必须 ASCII 或 UTF-8；`.ps1` 含中文必须带 UTF-8 BOM | 中文注释变乱码、脚本语法报错 |

已启用 git 钩子，**每次 `git commit` 前自动跑一遍**，不通过就拒绝提交
（确实要跳过时用 `git commit --no-verify`；想彻底关掉就删掉 `.git/hooks/pre-commit`）。

## 6. 已知工程欠账（确认过，属于有意取舍）

以下是自检时确认为真、但**故意暂不修改**的问题。记录在案是为了避免它们被当成"新发现的 bug"
反复排查，也避免有人"顺手"改出一个大 diff：

| 欠账 | 现状 | 为什么暂不改 |
| --- | --- | --- |
| 14 个文件是 GBK/ANSI 编码 | 5 个 `keilkilll.bat`（`1-0`、`2-0` 及三个标准库工程）、3 个 `User/stm32f4xx.h`、3 个 `Libraries/CMSIS/system_stm32f4xx.c`、3 个 `Libraries/STM32F4xx_StdPeriph_Driver/src/stm32f4xx_qspi.c` | 都是 ST 官方库与模板原样拷入的文件，转成 UTF-8 只会产生"看不出改了什么"的巨大 diff。策略是冻结存量、禁止增量，清单见脚本顶部的 `KnownNonUtf8` |
| `_LED扫描测试/main.c` 是孤立文件 | 不属于任何 Keil 工程，没有任何 `Template.uvprojx` 引用它 | 当作草稿本即可；但要记得它不会被编译，也不会被验证 |
| 三个标准库工程各存一份 `Libraries/` | `3-0`、`4-0 玩转LED`、`5-0 按键控制LED` 各 82 个文件，三者逐字节完全相同 | git 只存一份（自动去重），代价仅是工作区重复；改成共享目录要动 Keil 工程的相对路径，风险大于收益 |
| `keilkilll.bat` 重复 5 份 | 5 个工程目录下逐字节相同 | 模板自带的清理脚本，删任何一份都可能让对应工程少个工具 |
| 没有 LICENSE / 第三方声明 | 仓库内含 ST 的 StdPeriph 驱动与 ARM 的 CMSIS 源码 | 补 LICENSE 要先确认你对自己代码的授权意图，不适合替你做主 |

另外 `.uvprojx` 工程文件本身**全部使用相对路径**，已确认可移植，这是刻意保持的，不要改成绝对路径。
