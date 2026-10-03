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
│  └─ 4-0 点亮一个LED/          Keil 工程：标准库点灯
├─ _LED扫描测试/main.c          单文件练习代码
├─ 资料F407/                    【不提交】427MB 开发板 PDF/CHM 资料
├─ STM32F4xx_DSP_StdPeriph_Lib_V1.5.1/  【不提交】269MB ST 官方库完整发行包
├─ .gitignore                   Keil + 大文件 忽略规则
└─ .gitattributes               Windows/Keil 换行符保护
```

每个工程的源码在 `User/`，库在 `Libraries/`，工程文件是 `Template.uvprojx`。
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
