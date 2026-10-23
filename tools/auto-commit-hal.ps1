#Requires -Version 5.1
<#
.SYNOPSIS
    自动提交 HAL+CubeMX开发STM32 目录下的代码并推送到 Gitee。

.DESCRIPTION
    供 Windows 计划任务在指定时间调用，也可以手动运行。

    设计上的三条边界：
      1. 只处理 -Target 指定的子目录。仓库里其它任何改动（哪怕是别的目录的）
         都不会被这个脚本暂存或提交。
      2. 编译产物、个人配置、VS 缓存由 .gitignore 排除，不会被带进来。
      3. 自动提交只承担"备份代码"的职责，因此 commit 时跳过 pre-commit 的
         文档自检；如果文档真的漂移了，那是需要人工同步的事，不该阻塞备份。

    日志写到 tools/logs/auto-commit-<时间戳>.log（该目录已被 .gitignore 排除）。

.PARAMETER Target
    要提交的目录，相对仓库根。默认 HAL+CubeMX开发STM32。

.PARAMETER DryRun
    只列出会被提交的文件，不写索引、不提交、不推送。

.PARAMETER NoPush
    只提交、不推送。

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\auto-commit-hal.ps1 -DryRun

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\auto-commit-hal.ps1
#>
[CmdletBinding()]
param(
    [string]$Target = 'HAL+CubeMX开发STM32',
    [string]$Branch = 'main',
    [string]$Remote = 'origin',
    [switch]$DryRun,
    [switch]$NoPush
)

# 5.1 下 $PSNativeCommandUseErrorActionPreference 不存在，赋值无害；7.3+ 下用它避免
# git 写到 stderr 的进度信息被当成 terminating error。
$PSNativeCommandUseErrorActionPreference = $false
$ErrorActionPreference = 'Continue'

$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path -LiteralPath (Join-Path $repoRoot '.git'))) {
    Write-Host "不是 git 仓库：$repoRoot"
    exit 1
}

# ---------------------------------------------------------------------------
# 日志
# ---------------------------------------------------------------------------
$logDir = Join-Path $repoRoot 'tools\logs'
if (-not (Test-Path -LiteralPath $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
$stamp   = Get-Date -Format 'yyyyMMdd-HHmmss'
$logFile = Join-Path $logDir ("auto-commit-$stamp.log")

function Write-Log {
    param([string]$Message)
    $line = '[{0}] {1}' -f (Get-Date -Format 'HH:mm:ss'), $Message
    Write-Host $line
    Add-Content -LiteralPath $logFile -Value $line -Encoding UTF8
}

# 统一封装 git 调用：返回退出码 + 合并后的文本输出
function Invoke-Git {
    param([string[]]$GitArgs)
    $out  = & git -C $repoRoot -c core.quotepath=false @GitArgs 2>&1
    $code = $LASTEXITCODE
    $text = ($out | ForEach-Object { "$_" }) -join "`n"
    return [PSCustomObject]@{ Code = $code; Text = $text }
}

# 把常见失败翻译成人话，避免日志里只剩一行 fatal 看不懂
function Get-FailureHint {
    param([string]$Text)
    if ($Text -match 'index\.lock' -and $Text -match 'Permission denied') {
        return '提示：写不了 .git/index.lock。如果在 DSH 沙箱内运行，这是沙箱的低完整性限制，请改在普通终端或计划任务里运行。'
    }
    if ($Text -match 'signal pipe') {
        return '提示：Git 自带的 ssh 在该环境不可用，可设置 GIT_SSH_COMMAND 指向 Windows 自带 OpenSSH。'
    }
    if ($Text -match 'Could not read from remote repository') {
        return '提示：SSH 认证或远程地址有问题，先用 ssh -T git@gitee.com 验证密钥。'
    }
    return $null
}

# ---------------------------------------------------------------------------
# 守卫：目标目录必须存在，且必须真的在仓库内部
# ---------------------------------------------------------------------------
$targetPath = Join-Path $repoRoot $Target
if (-not (Test-Path -LiteralPath $targetPath -PathType Container)) {
    Write-Log "错误：目标目录不存在：$targetPath"
    exit 1
}
$resolved = (Resolve-Path -LiteralPath $targetPath).Path
if (-not $resolved.StartsWith($repoRoot + '\')) {
    Write-Log "错误：目标目录不在仓库内，已中止：$resolved"
    exit 1
}

Write-Log '==== 自动提交开始 ===='
Write-Log "仓库根  ：$repoRoot"
Write-Log "目标目录：$resolved"
if ($DryRun) { Write-Log '模式    ：试运行（不写索引、不提交、不推送）' }

# ---------------------------------------------------------------------------
# 守卫：当前分支必须是预期分支，否则宁可不动
# ---------------------------------------------------------------------------
$cur = (Invoke-Git @('rev-parse', '--abbrev-ref', 'HEAD')).Text.Trim()
if ($cur -ne $Branch) {
    Write-Log "错误：当前分支是「$cur」，不是预期的「$Branch」，已中止。"
    exit 1
}

# ---------------------------------------------------------------------------
# 推送兜底：若仓库没配 core.sshCommand，临时改用 Windows 自带 OpenSSH。
# （Git 自带的 cygwin ssh 在受限环境里可能报 couldn't create signal pipe）
# ---------------------------------------------------------------------------
$sshCmd = (Invoke-Git @('config', '--get', 'core.sshCommand')).Text.Trim()
if (-not $sshCmd) {
    $winSsh = 'C:/Windows/System32/OpenSSH/ssh.exe'
    if (Test-Path -LiteralPath $winSsh) {
        $env:GIT_SSH_COMMAND = $winSsh
        Write-Log '未配置 core.sshCommand，已临时改用 Windows OpenSSH'
    }
}

# ---------------------------------------------------------------------------
# 试运行
#
# 注意这里**不用** git add --dry-run：它同样要建 .git/index.lock，
# 在受限环境（如 DSH 沙箱）里会被拒绝。改成两个纯只读查询，效果等价：
#   git diff --name-only      → 已跟踪文件的修改/删除
#   git ls-files --others     → 未跟踪、且未被 .gitignore 忽略的新文件
# 两者的并集就是 git add -A 会暂存的内容。
# ---------------------------------------------------------------------------
if ($DryRun) {
    $changed = Invoke-Git @('diff', '--name-only', '--', $Target)
    $others  = Invoke-Git @('ls-files', '--others', '--exclude-standard', '--', $Target)
    if ($changed.Code -ne 0 -or $others.Code -ne 0) {
        Write-Log "错误：读取改动列表失败`n$($changed.Text)`n$($others.Text)"
        exit 1
    }
    $lines = @()
    $lines += @($changed.Text -split "`n" | Where-Object { $_.Trim() })
    $lines += @($others.Text  -split "`n" | Where-Object { $_.Trim() })
    $lines = @($lines | Sort-Object -Unique)

    if ($lines.Count -eq 0) {
        Write-Log '没有需要提交的改动。'
        exit 0
    }
    Write-Log ("会提交 {0} 个文件：" -f $lines.Count)
    foreach ($l in $lines) { Write-Log "  $l" }
    exit 0
}

# ---------------------------------------------------------------------------
# 暂存：只暂存目标目录
# ---------------------------------------------------------------------------
$add = Invoke-Git @('add', '-A', '--', $Target)
if ($add.Code -ne 0) {
    Write-Log "错误：git add 失败`n$($add.Text)"
    $hint = Get-FailureHint $add.Text
    if ($hint) { Write-Log $hint }
    exit 1
}

$staged = Invoke-Git @('diff', '--cached', '--name-only', '--', $Target)
$stagedFiles = @($staged.Text -split "`n" | Where-Object { $_.Trim() })

if ($stagedFiles.Count -eq 0) {
    Write-Log '没有需要提交的改动，结束。'
    exit 0
}

$bytes = 0
foreach ($f in $stagedFiles) {
    $p = Join-Path $repoRoot $f
    if (Test-Path -LiteralPath $p) { $bytes += (Get-Item -LiteralPath $p).Length }
}
Write-Log ("暂存 {0} 个文件，约 {1:N1} MB" -f $stagedFiles.Count, ($bytes / 1MB))

# ---------------------------------------------------------------------------
# 提交：--no-verify 跳过文档自检（自动任务只管备份代码）
# ---------------------------------------------------------------------------
$msg = '自动提交 {0}（{1}）：{2} 个文件' -f $Target, (Get-Date -Format 'yyyy-MM-dd HH:mm'), $stagedFiles.Count
$commit = Invoke-Git @('commit', '--no-verify', '-m', $msg)
if ($commit.Code -ne 0) {
    Write-Log "错误：git commit 失败`n$($commit.Text)"
    $hint = Get-FailureHint $commit.Text
    if ($hint) { Write-Log $hint }
    exit 1
}
Write-Log "已提交：$msg"

$head = (Invoke-Git @('rev-parse', '--short', 'HEAD')).Text.Trim()
Write-Log "提交号：$head"

if ($NoPush) {
    Write-Log '已跳过推送（-NoPush）'
    Write-Log '==== 结束 ===='
    exit 0
}

# ---------------------------------------------------------------------------
# 推送
# ---------------------------------------------------------------------------
$push = Invoke-Git @('push', $Remote, $Branch)
if ($push.Code -ne 0) {
    Write-Log "错误：git push 失败`n$($push.Text)"
    $hint = Get-FailureHint $push.Text
    if ($hint) { Write-Log $hint }
    Write-Log "提交已在本地，稍后可手动执行：git push $Remote $Branch"
    exit 1
}
Write-Log ("推送成功：{0}/{1}" -f $Remote, $Branch)
Write-Log '==== 结束 ===='
exit 0
