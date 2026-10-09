# STM32F407 学习笔记（stm32f407xuexi）

个人 STM32F407 学习仓库 —— 普中/天马 F407 开发板（**STM32F407ZGT6**），Keil MDK5 开发环境。

- Gitee：<https://gitee.com/lin-jiecheng/stm32f407xuexi>
- SSH：`git@gitee.com:lin-jiecheng/stm32f407xuexi.git`

## 目录结构

| 目录 | 说明 |
| --- | --- |
| `1-0 寄存器模板创建/` | 寄存器版工程模板（不依赖标准库） |
| `2-0 寄存器点亮LED/` | 寄存器版：点亮一个 LED |
| `标准库开发F407/3-0 库函数模板创建/` | 标准外设库（StdPeriph）版工程模板 |
| `标准库开发F407/4-0 玩转LED/` | 标准库版：用自写的 `Hardware/LED.c` 驱动点灯 |
| `标准库开发F407/5-0 按键控制LED/` | 按键控制 LED（按键代码尚未开始写，当前是 4-0 的副本） |
| `_LED扫描测试/main.c` | LED 扫描测试练习代码（草稿本，不属于任何 Keil 工程） |
| `tools/check-docs.ps1` | 文档自检脚本，见下文「文档自检」 |

每个 Keil 工程的源码位于 `User/`，库文件位于 `Libraries/`，自己写的驱动位于 `Hardware/`，
用 Keil 打开工程根目录下的 `Template.uvprojx` 即可。

## 未纳入版本管理的内容

以下内容刻意**没有**提交（详见 `.gitignore`），但它们仍保留在本地磁盘上：

| 路径 | 大小 | 原因 |
| --- | --- | --- |
| `资料F407/` | 约 427 MB | 开发板 PDF/CHM 资料；其中 3 个 PDF 单个 100~120 MB，超过 Gitee 单文件 100 MB 上限，无法推送 |
| `STM32F4xx_DSP_StdPeriph_Lib_V1.5.1/` | 约 269 MB | ST 官方标准外设库完整发行包，ST 官网可免费下载；各工程内已有精简副本 |
| `Obj/`、`DebugConfig/`、`*.uvoptx`、`*.uvguix.*` | — | Keil 编译产物与个人界面/调试配置，可自动重新生成 |
| `*.bak`、`*.bak_gbk`、`*.orig` 等手工备份 | — | 版本历史已由 git 承担，无需额外副本 |

克隆本仓库后，直接打开任一工程的 `Template.uvprojx` 即可编译——
各工程的 `Libraries/` 下已包含构建所需的 CMSIS 与 StdPeriph 源码。

## 提交约定

- 只提交手写源码与 Keil 工程文件（`*.uvprojx`）。
- 编译一次就会变化的产物（`Obj/`、`*.crf`、`*.o`、`*.hex`、`*.map` …）一律不提交。
- 仓库为 Windows/Keil 工程，`.gitattributes` 已禁止换行符转换，避免工程文件被破坏。

```powershell
git add -A
git commit -m "说明"
git push origin main
```

## 文档自检

文档写在纸上就没人验证，是文档腐化的根因。`tools/check-docs.ps1` 把文档里的断言
（路径、远程地址、被排除的目录、目录结构、编码策略）变成可执行检查，
逐条和仓库真实状态比对，不一致就返回退出码 1。

改动文档、新增工程或调整 `.gitignore` 之后跑一次即可。注意本机只装了
**Windows PowerShell 5.1**，请用 `powershell` 而不是 `pwsh`：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools\check-docs.ps1
```

已启用 git 钩子，每次 `git commit` 前会自动跑一遍并拦截不合规的提交。
六组检查的细节与已知工程欠账见 [AGENTS.md](AGENTS.md)。
