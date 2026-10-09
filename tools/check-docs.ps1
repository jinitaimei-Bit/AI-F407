#Requires -Version 5.1
<#
.SYNOPSIS
    仓库文档自检 —— 校验 AGENTS.md / README.md 的断言与仓库真实状态是否一致。

.DESCRIPTION
    文档一旦写下就再没人验证，是文档腐化的根因。本脚本把文档里的"断言"
    变成可执行的检查：任何一处漂移都以非 0 退出码报告出来，避免文档
    悄悄地说谎。

    六组检查：
      1 文档规范     Markdown 结构：代码块闭合、表格列数、相对链接、标题层级
      2 身份事实     文档中的本地路径 / 远程地址 / 分支 / 身份 vs 真实 git 状态
      3 排除清单     文档声称"不提交"的目录确实被忽略；且没有文件被 git add -f 强推
      4 结构树       真实顶层目录与 Keil 工程都已登记在 AGENTS.md 中
      5 卫生与可移植  超大文件、编译产物误入库、绝对路径泄漏
      6 编码一致     新增文本文件必须是 ASCII 或 UTF-8（历史 GBK 文件已冻结，见下）

    退出码：0 = 全部通过；1 = 存在不合规项。

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File tools\check-docs.ps1
#>

[CmdletBinding()]
param(
    # 仓库根目录。默认取本脚本所在目录的上一级（即 tools/ 的父目录）。
    [string]$RepoRoot
)

# git 把进度/提示写到 stderr，这样设置可避免它被当成 PowerShell 错误。
$PSNativeCommandUseErrorActionPreference = $false
$ErrorActionPreference = 'Stop'

# ---------------------------------------------------------------------------
# 已知的"历史遗留"非 UTF-8 文件（GBK/ANSI 编码）——故意冻结，不要求转换。
#
# 为什么不直接全部转成 UTF-8？因为这些是 ST 官方库原样拷进来的文件，
# 转换它们只会产生一个几百行"看不出改了什么"的巨大 diff，而代码逻辑毫无变化。
# 工程上的正确做法是"冻结存量、禁止增量"：旧文件保持原样，新增文件必须是 UTF-8。
#
# 如果你确实转换了某个文件，把它从下面删掉即可，脚本会替你确认。
# ---------------------------------------------------------------------------
$KnownNonUtf8 = @(
    '1-0 寄存器模板创建/keilkilll.bat'
    '2-0 寄存器点亮LED/keilkilll.bat'
    '标准库开发F407/3-0 库函数模板创建/keilkilll.bat'
    '标准库开发F407/4-0 玩转LED/keilkilll.bat'
    '标准库开发F407/5-0 按键控制LED/keilkilll.bat'
    '标准库开发F407/3-0 库函数模板创建/User/stm32f4xx.h'
    '标准库开发F407/4-0 玩转LED/User/stm32f4xx.h'
    '标准库开发F407/5-0 按键控制LED/User/stm32f4xx.h'
    '标准库开发F407/3-0 库函数模板创建/Libraries/CMSIS/system_stm32f4xx.c'
    '标准库开发F407/4-0 玩转LED/Libraries/CMSIS/system_stm32f4xx.c'
    '标准库开发F407/5-0 按键控制LED/Libraries/CMSIS/system_stm32f4xx.c'
    '标准库开发F407/3-0 库函数模板创建/Libraries/STM32F4xx_StdPeriph_Driver/src/stm32f4xx_qspi.c'
    '标准库开发F407/4-0 玩转LED/Libraries/STM32F4xx_StdPeriph_Driver/src/stm32f4xx_qspi.c'
    '标准库开发F407/5-0 按键控制LED/Libraries/STM32F4xx_StdPeriph_Driver/src/stm32f4xx_qspi.c'
)

# 允许出现本机绝对路径的文件（这些文件的职责就是登记路径）。
$AbsolutePathAllowList = @('AGENTS.md', 'README.md', 'tools/check-docs.ps1')

# 单个文件的体积上限（MB）。Gitee 免费仓库单文件硬上限是 100MB。
$MaxFileSizeMB = 20

$failures = New-Object System.Collections.Generic.List[string]
$notes    = New-Object System.Collections.Generic.List[string]

function Add-Failure { param([string]$m) $script:failures.Add($m) }
function Add-Note    { param([string]$m) $script:notes.Add($m) }
function Invoke-Git  { & git -C $RepoRoot -c core.quotepath=false @args }

function Write-Section { param([string]$t) Write-Host ''; Write-Host "== $t" }

# ---------------------------------------------------------------------------
# 默认仓库根 = 本脚本所在目录（tools/）的上一级。
# 这里刻意不用 PS7 才支持的 (if ...) 表达式写法：那在 Windows PowerShell 5.1 上会报
# "The term 'if' is not recognized"，而本脚本要求 5.1 也能直接运行。
if (-not $RepoRoot) {
    if ($PSScriptRoot) { $RepoRoot = Split-Path -Parent $PSScriptRoot }
    else { $RepoRoot = (Get-Location).Path }
}
$RepoRoot = (Resolve-Path -LiteralPath $RepoRoot).Path

if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot '.git'))) {
    Write-Host "不是 git 仓库：$RepoRoot"
    exit 1
}

# 检查范围 = 已跟踪 + 未跟踪但未被忽略的文件，也就是"下次提交会包含的全部文件"。
# 这样在 git add 之前跑就能发现问题，而不是等提交时被钩子拦下来。
$tracked = @(Invoke-Git ls-files --cached --others --exclude-standard)
# 仅已跟踪的文件：给第 3 组的"强推守卫"用（判断有没有被跟踪却仍匹配忽略规则的文件）。
$trackedOnly = @(Invoke-Git ls-files --cached)
$agentsPath = Join-Path $RepoRoot 'AGENTS.md'
$readmePath = Join-Path $RepoRoot 'README.md'

if (-not (Test-Path -LiteralPath $agentsPath)) { Write-Host "缺少 AGENTS.md"; exit 1 }
$agentsText = Get-Content -LiteralPath $agentsPath -Raw -Encoding UTF8
$readmeText = if (Test-Path -LiteralPath $readmePath) { Get-Content -LiteralPath $readmePath -Raw -Encoding UTF8 } else { '' }

Write-Host "仓库：$RepoRoot"
Write-Host "纳入检查的文件：$($tracked.Count) 个（含未跟踪但会提交的）"

# ===========================================================================
Write-Section '1/6 文档规范（Markdown 结构）'

$documents = @('AGENTS.md', 'README.md') | Where-Object { Test-Path -LiteralPath (Join-Path $RepoRoot $_) }

# --- 相对链接：指向仓库内文件的 [文本](路径) 必须真实存在 -------------------
$linkPattern = [regex]'\[([^\]]*)\]\(([^)\s]+)\)'
foreach ($doc in $documents) {
    $full = Join-Path $RepoRoot $doc
    $text = Get-Content -LiteralPath $full -Raw -Encoding UTF8

    # 代码块围栏必须成对闭合
    $fences = @([regex]::Matches($text, '(?m)^\s*```'))
    if ($fences.Count % 2 -ne 0) { Add-Failure "$doc 代码块围栏未闭合，共 $($fences.Count) 个（应为偶数）" }

    # 文件应以换行结尾
    $bytes = [System.IO.File]::ReadAllBytes($full)
    if ($bytes.Length -gt 0 -and $bytes[-1] -ne 0x0A) { Add-Note "$doc 文件末尾缺少换行符" }

    # 标题层级不跳级（h1 -> h3 之类）
    $prevLevel = 0
    $lineNo = 0
    foreach ($line in ($text -split "`r?`n")) {
        $lineNo++
        if ($line -match '^(#+)\s') {
            $level = $Matches[1].Length
            if ($prevLevel -gt 0 -and $level -gt $prevLevel + 1) {
                Add-Note "$doc 第 $lineNo 行标题层级从 h$prevLevel 跳到 h$level"
            }
            $prevLevel = $level
        }
    }

    # 表格：同一张表的列数要一致，且必须有分隔行
    $lines = $text -split "`r?`n"
    $i = 0
    while ($i -lt $lines.Count) {
        if ($lines[$i].TrimStart().StartsWith('|')) {
            $start = $i + 1
            $block = @()
            while ($i -lt $lines.Count -and $lines[$i].TrimStart().StartsWith('|')) { $block += $lines[$i]; $i++ }
            $counts = @($block | ForEach-Object { ((($_ -replace '^\s*\|', '') -replace '\|\s*$', '')).Split('|').Count })
            if (($counts | Sort-Object -Unique).Count -gt 1) {
                Add-Failure "$doc 第 $start 行起的表格列数不一致：$($counts -join ',')"
            }
            if ($block.Count -lt 2 -or $block[1] -notmatch '^\s*\|[\s:|-]+\|\s*$') {
                Add-Failure "$doc 第 $start 行起的表格缺少分隔行"
            }
        }
        else { $i++ }
    }

    # 仓库内相对链接
    foreach ($m in $linkPattern.Matches($text)) {
        $target = $m.Groups[2].Value
        if ($target -match '^(https?:|mailto:|#)') { continue }
        $path = ($target -split '#')[0]
        if (-not $path) { continue }
        if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot $path))) {
            Add-Failure "$doc 相对链接失效：[$($m.Groups[1].Value)]($target)"
        }
    }
}
if ($failures.Count -eq 0) { Write-Host '  Markdown 结构检查通过' }

# ===========================================================================
Write-Section '2/6 身份事实（文档 vs 真实 git 状态）'

function Get-DocFact {
    param([string]$Label)
    $pattern = '(?m)^\|\s*' + [regex]::Escape($Label) + '\s*\|\s*`([^`]+)`'
    $m = [regex]::Match($agentsText, $pattern)
    if ($m.Success) { return $m.Groups[1].Value }
    return $null
}

# 归一化后再比较，避免"写法不同"被误判成"不一致"：
#   - 统一路径分隔符、去掉结尾斜杠；
#   - 对 git 地址额外忽略结尾的 .git —— https://gitee.com/a/b 与
#     https://gitee.com/a/b.git 指向同一个仓库，不算文档漂移。
function Get-NormalizedTarget {
    param([string]$Value)
    $v = $Value.Replace('\', '/').TrimEnd('/')
    if ($v -match '^(https?://|git@)') { $v = $v -replace '\.git$', '' }
    return $v
}

function Compare-Identity {
    param([string]$Label, [string]$Documented, [string]$Actual, [switch]$Soft)
    if (-not $Documented) { Add-Failure "AGENTS.md 缺少「$Label」一行"; return }
    $a = Get-NormalizedTarget $Documented
    $b = Get-NormalizedTarget $Actual
    if ($a -ne $b) {
        $msg = "「$Label」不一致：文档写 $Documented，实际是 $Actual"
        if ($Soft) { Add-Note $msg } else { Add-Failure $msg }
    }
}

$docRoot    = Get-DocFact '本地绝对路径'
$docSsh     = Get-DocFact 'Gitee 远程（SSH）'
$docHttps   = Get-DocFact 'Gitee 远程（HTTPS）'
$docRemote  = Get-DocFact 'Git 远程名'
$docBranch  = Get-DocFact '默认分支'

$actualUrl    = (Invoke-Git remote get-url origin)
$actualBranch = (Invoke-Git rev-parse --abbrev-ref HEAD)
$actualRemotes = @(Invoke-Git remote)

Compare-Identity -Label '本地绝对路径' -Documented $docRoot -Actual $RepoRoot
Compare-Identity -Label 'Gitee 远程（SSH）' -Documented $docSsh -Actual $actualUrl

# 从 SSH 地址推导 HTTPS 地址，验证文档里的两个地址指向同一个仓库
if ($docSsh -match '^git@([^:]+):(.+?)(\.git)?$') {
    $derivedHttps = "https://$($Matches[1])/$($Matches[2])"
    Compare-Identity -Label 'Gitee 远程（HTTPS）' -Documented $docHttps -Actual $derivedHttps
}

if ($docRemote -and $actualRemotes -notcontains $docRemote) {
    Add-Failure "「Git 远程名」文档写 $docRemote，但实际远程是：$($actualRemotes -join ', ')"
}
if ($docBranch -and $docBranch -ne $actualBranch) {
    Add-Failure "「默认分支」文档写 $docBranch，但当前分支是 $actualBranch"
}

# 身份属于"可能是有意为之"的信息，只提示不判失败
$actualName  = (Invoke-Git config --get user.name)
$actualEmail = (Invoke-Git config --get user.email)
if ($actualName  -and $agentsText -notmatch ([regex]::Escape($actualName)))  { Add-Note "git user.name「$actualName」未出现在 AGENTS.md 中" }
if ($actualEmail -and $agentsText -notmatch ([regex]::Escape($actualEmail))) { Add-Note "git user.email「$actualEmail」未出现在 AGENTS.md 中" }

# 上游跟踪
$upstream = (Invoke-Git rev-parse --abbrev-ref '@{upstream}' 2>$null)
if (-not $upstream) { Add-Note "$actualBranch 未设置上游分支（git push -u origin $actualBranch）" }

Write-Host "  本地路径 / SSH / HTTPS / 远程名 / 分支 已比对"

# ===========================================================================
Write-Section '3/6 排除清单（文档声称不提交的，必须真的被忽略）'

# 文档承诺"仍在本地磁盘上、只是不提交"的大目录
$bigExcluded = @('资料F407', 'STM32F4xx_DSP_StdPeriph_Lib_V1.5.1')
foreach ($d in $bigExcluded) {
    if ($agentsText -notmatch ([regex]::Escape($d))) { Add-Failure "AGENTS.md 未登记被排除的目录：$d" }
    if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot $d))) {
        Add-Failure "文档说 $d 保留在本地，但磁盘上已不存在（请更新文档）"
    }
    & git -C $RepoRoot check-ignore -q -- "$d/__probe__"
    if ($LASTEXITCODE -ne 0) { Add-Failure "$d 并未被 .gitignore 忽略" }
}

# 反向守卫：已被跟踪的文件不应再匹配任何忽略规则（即没人用过 git add -f）
$forceAdded = @($trackedOnly | & git -C $RepoRoot check-ignore --stdin)
if ($forceAdded.Count -gt 0) {
    foreach ($f in $forceAdded) { Add-Failure "已被跟踪却匹配 .gitignore 规则（疑似 git add -f）：$f" }
}

Write-Host "  $($bigExcluded.Count) 个大目录已确认忽略，无强推文件"

# ===========================================================================
Write-Section '4/6 结构树（真实目录 / 工程都登记在 AGENTS.md 中）'

$realDirs = @(Get-ChildItem -LiteralPath $RepoRoot -Directory -Force |
    Where-Object { $_.Name -ne '.git' } | Select-Object -ExpandProperty Name)
foreach ($d in $realDirs) {
    if ($agentsText -notmatch ([regex]::Escape($d))) { Add-Failure "顶层目录未在 AGENTS.md 中登记：$d" }
}

# 只统计磁盘上真实存在的工程：索引里可能还留着"已删除但尚未暂存"的旧工程文件，
# 那不是真实存在的工程，不该要求文档为它登记。
$projects = @($tracked |
    Where-Object { $_ -like '*.uvprojx' -and (Test-Path -LiteralPath (Join-Path $RepoRoot $_)) } |
    ForEach-Object { Split-Path $_ -Parent })
foreach ($p in $projects) {
    $name = Split-Path $p -Leaf
    if ($agentsText -notmatch ([regex]::Escape($name))) { Add-Failure "Keil 工程未在 AGENTS.md 中登记：$name" }
}

Write-Host "  $($realDirs.Count) 个顶层目录、$($projects.Count) 个 Keil 工程已登记"

# ===========================================================================
Write-Section '5/6 卫生与可移植性'

# --- 单文件体积 ---
$bigFiles = @()
foreach ($f in $tracked) {
    $full = Join-Path $RepoRoot $f
    if (-not (Test-Path -LiteralPath $full)) { continue }
    $len = (Get-Item -LiteralPath $full).Length
    if ($len -gt $MaxFileSizeMB * 1MB) { $bigFiles += ('{0} ({1:N1} MB)' -f $f, ($len / 1MB)) }
}
foreach ($f in $bigFiles) { Add-Failure "单个文件超过 $MaxFileSizeMB MB，Gitee 可能拒绝：$f" }

# --- 编译产物 / 个人配置误入库 ---
$artifactPattern = '(^|/)(Obj|Listings|Objects|DebugConfig)/|\.(o|obj|omf|d|crf|dep|axf|elf|hex|bin|lnp|sct|map|lst|htm|iex|tra|plg|rpt|tmp|ddk|edk|mpf|mpj)$|\.uvoptx$|\.uvguix\.|\.build_log\.|\.__i$'
foreach ($f in $tracked) {
    if ($f -match $artifactPattern) { Add-Failure "编译产物/个人配置被提交了：$f" }
}

# --- 绝对路径泄漏（会跟着仓库跑到别人机器上）---
$absHits = @(Invoke-Git grep -l -I -F -e $RepoRoot -e ($RepoRoot.Replace('\', '/')) -- .)
foreach ($f in $absHits) {
    if ($AbsolutePathAllowList -notcontains $f) {
        Add-Failure "文件里写死了本机绝对路径 $RepoRoot（换台机器就失效）：$f"
    }
}

# --- Keil 工程必须用相对路径，否则克隆到别的目录就找不到源文件 ---
$absProj = @(Invoke-Git grep -l -I -E '<FilePath>[A-Za-z]:' -- '*.uvprojx')
foreach ($f in $absProj) { Add-Failure "Keil 工程使用绝对路径，不可移植：$f" }

if ($bigFiles.Count -eq 0 -and $absProj.Count -eq 0) { Write-Host "  无超大文件、无编译产物入库、无绝对路径泄漏" }

# ===========================================================================
Write-Section '6/6 编码一致（冻结存量，禁止增量）'

$textPattern = '\.(c|h|s|md|bat|txt|uvprojx)$'
$strictUtf8 = New-Object System.Text.UTF8Encoding($false, $true)
# ISO-8859-1（代码页 28591）把每个字节 1:1 映射成一个字符，于是"有没有非 ASCII 字节"
# 可以用正则一次性判断，比在 PowerShell 里逐字节循环快几个数量级（仓库里有 750KB 的头文件）。
$latin1 = [System.Text.Encoding]::GetEncoding(28591)
$utf8Chinese = 0
$stillFrozen = @()
$newBad = @()

foreach ($f in $tracked) {
    if ($f -notmatch $textPattern) { continue }
    $full = Join-Path $RepoRoot $f
    if (-not (Test-Path -LiteralPath $full)) { continue }
    $bytes = [System.IO.File]::ReadAllBytes($full)

    if ($latin1.GetString($bytes) -notmatch '[\u0080-\u00FF]') { continue }

    $isUtf8 = $true
    try { [void]$strictUtf8.GetString($bytes) } catch { $isUtf8 = $false }

    if ($isUtf8) { $utf8Chinese++; continue }

    if ($KnownNonUtf8 -contains $f) { $stillFrozen += $f }
    else { $newBad += $f }
}

foreach ($f in $newBad) {
    Add-Failure "新增非 UTF-8 文本文件（GBK/ANSI），请另存为 UTF-8：$f"
}

# 已冻结的文件如果被转成 UTF-8 了，提醒把它从清单里删掉（保持清单真实）
$fixedUp = @($KnownNonUtf8 | Where-Object { $tracked -contains $_ -and $stillFrozen -notcontains $_ })
foreach ($f in $fixedUp) { Add-Note "已不再是 GBK，可从脚本顶部 KnownNonUtf8 清单移除：$f" }

# PowerShell 脚本：含非 ASCII 时必须带 UTF-8 BOM。
# 原因：Windows PowerShell 5.1 在没有 BOM 时会按系统 ANSI（简体中文机器上是 GBK）读取 .ps1，
# 中文全部变成乱码，甚至因为乱码破坏了引号配对而直接语法报错——本脚本自己就踩过这个坑。
foreach ($f in @($tracked | Where-Object { $_ -like '*.ps1' })) {
    $full = Join-Path $RepoRoot $f
    if (-not (Test-Path -LiteralPath $full)) { continue }
    $bytes = [System.IO.File]::ReadAllBytes($full)
    $hasBom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    if ($hasBom) { continue }
    if ($latin1.GetString($bytes) -match '[\u0080-\u00FF]') {
        Add-Failure "PowerShell 脚本含非 ASCII 却没有 UTF-8 BOM（5.1 会按 GBK 读成乱码）：$f"
    }
}

Write-Host "  UTF-8 含中文：$utf8Chinese 个；冻结的 GBK：$($stillFrozen.Count)/$($KnownNonUtf8.Count) 个；新增违规：$($newBad.Count) 个"

# ===========================================================================
Write-Host ''
if ($notes.Count -gt 0) {
    Write-Host "提示（不阻塞，$($notes.Count) 条）："
    foreach ($n in $notes) { Write-Host "  - $n" }
}

if ($failures.Count -eq 0) {
    Write-Host ''
    Write-Host '结果：全部通过。文档与仓库状态一致。'
    exit 0
}

Write-Host ''
Write-Host "结果：$($failures.Count) 项不合规"
foreach ($f in $failures) { Write-Host "  x $f" }
exit 1
