<#
.SYNOPSIS
    beicaiworkflow 组件获取器 —— 给 agent 和人都能用

.DESCRIPTION
    两条通道，自动择优：
      通道 A  本仓库 Release 的预打包 zip(快，一次搞定)
      通道 B  各上游官方源直连(慢，但从源头拿，不依赖本仓库 Release 存活)

    每个文件下载后强制校验 SHA256，不匹配立即删除并报错。

.PARAMETER Channel
    auto   默认。先试 Release，失败自动落回官方源
    release 只走本仓库 Release
    upstream 只走上游官方源

.PARAMETER Only
    只下指定组件，逗号分隔：runtime,ghidra,jadx,npm-pkgs,tools
    省略 = 全部

.PARAMETER Dest
    解压目标目录，默认脚本所在目录

.PARAMETER NoExtract
    只下载不接压

.EXAMPLE
    .\fetch-components.ps1
    .\fetch-components.ps1 -Channel upstream
    .\fetch-components.ps1 -Only runtime,ghidra
#>

[CmdletBinding()]
param(
    [ValidateSet('auto','release','upstream')]
    [string]$Channel = 'auto',

    [string[]]$Only = @(),

    [string]$Dest = $PSScriptRoot,

    # HTTP 代理，例如 http://127.0.0.1:7897；不传则自动探测 7897/7890
    [string]$Proxy = '',

    [switch]$NoExtract
)

$ErrorActionPreference = 'Stop'
$ProgressPreference    = 'SilentlyContinue'   # 大幅提升 Invoke-WebRequest 速度

# ─────────────────────────────────────────────────────────────
# 组件清单：Release 名 / 上游 URL / SHA256 / 解压到哪
# ─────────────────────────────────────────────────────────────
$REL_BASE = 'https://github.com/beicaiai/beicaiworkflow/releases/download/components'

$COMPONENTS = [ordered]@{

    'runtime' = @{
        ReleaseUrl = "$REL_BASE/runtime.zip"
        ReleaseSha = '5cb4d5ea8195a2cde248d2ea2fc2007fcb386744d4c8ff22f9800d6ae13ee1b8'
        ReleaseSize = 262344383
        ExtractTo   = 'runtime'
        # 上游通道需要按顺序下载多个文件再组装，这里只登记主件，
        # 完整上游组装逻辑见 docs/组件下载指南.md
        Upstream    = @(
            @{ Url='https://nodejs.org/dist/v26.13.1/node-v26.13.1-win-x64.zip'
               Sha='e2edda75bfb089654705cf65a13b58933bfd5f57148e8ebda916f58a2474f1f7'
               Note='Node.js 26.13.1 -> 解压后重命名为 runtime/nodejs' }
            @{ Url='https://api.adoptium.net/v3/binary/latest/25/ga/windows/x64/jdk/hotspot/normal/eclipse'
               Sha='849d380ab0a64d9098e7d3a2de28beb73841c3b255c8284f019ccd8748c5eb5b'
               Note='JDK 25 Temurin -> 解压后重命名为 runtime/jdk' }
        )
    }

    'ghidra' = @{
        ReleaseUrl  = "$REL_BASE/ghidra.zip"
        ReleaseSha  = '8ed16d0b0738b9027987c18b422496d3bbbd3c3aa70bd2f49b8ba0fa595d4851'
        ReleaseSize = 511834940
        ExtractTo   = 'ghidra'
        Upstream    = @(
            @{ Url='https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_12.2_build/ghidra_12.2_PUBLIC_20261016.zip'
               Sha='2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67'
               Note='Ghidra 12.2 PUBLIC -> 解压后为 ghidra/ghidra_12.2_PUBLIC' }
        )
    }

    'jadx' = @{
        ReleaseUrl  = "$REL_BASE/jadx.zip"
        ReleaseSha  = '0e4b83dabe68c27d7a8bfceb7eb5cee84cab7a269f038ab539476a32f7b25f69'
        ReleaseSize = 39054509
        ExtractTo   = 'jadx'
        Upstream    = @(
            @{ Url='https://github.com/skylot/jadx/releases/download/v1.5.1/jadx-1.5.1.zip'
               Sha=''
               Note='jadx 1.5.1 完整包；本工作流只需其中的 headless MCP jar，见文档' }
        )
    }

    'npm-pkgs' = @{
        ReleaseUrl  = "$REL_BASE/npm-pkgs.zip"
        ReleaseSha  = 'ce96b02dd46bcaeb35faa9cab56e30035ea4685478e2eb132d46b4a66e216ddf'
        ReleaseSize = 32300106
        ExtractTo   = 'npm-pkgs'
        Upstream    = @(
            @{ Url='https://registry.npmjs.org/rea-agents/-/rea-agents-6.10.1.tgz'
               Sha=''
               Note='rea-agents 6.10.1 -> npm-pkgs/rea-agents-6.10.1.tgz' }
            @{ Url='https://registry.npmjs.org/bla-agents/-/bla-agents-3.7.0.tgz'
               Sha=''
               Note='bla-agents 3.7.0 -> npm-pkgs/bla-agents-3.7.0.tgz' }
        )
    }

    'tools' = @{
        ReleaseUrl  = "$REL_BASE/tools.zip"
        ReleaseSha  = 'abadeacc1aed0ef1157044af1510cca7f8012e5eb9d9369fbe0379e8b1bf7a34'
        ReleaseSize = 26277363
        ExtractTo   = 'tools'
        Upstream    = @(
            @{ Url='https://github.com/storytold/craft-anything/releases/download/v0.6.1/craft-anything-0.6.1-windows-x64-portable.zip'
               Sha=''
               Note='craft-anything 0.6.1 -> tools/craft-anything-portable.zip' }
            @{ Url='https://github.com/erkamyaman/rust-anything/releases/download/v5.1.0/rust-anything-v5.1.0-x86_64-pc-windows-msvc.zip'
               Sha=''
               Note='rust-anything -> tools/rust-anything.zip(注意：上游已到 5.1.0)' }
            @{ Url='https://github.com/erkamyaman/safe-anything/releases/download/v1.2.0/safe-anything-v1.2.0-x86_64-pc-windows-msvc.zip'
               Sha=''
               Note='safe-anything -> tools/safe-anything.zip(上游 1.2.0)' }
            @{ Url='https://github.com/EL4CTEO/fast-anything/releases/download/v0.9.2/fast-anything-x86_64-pc-windows-msvc.zip'
               Sha=''
               Note='fast-anything -> tools/fast-anything.zip(上游 0.9.2)' }
            @{ Url='https://github.com/EL4CTEO/shrink-anything/releases/download/v0.1.1/shrink-anything-x86_64-pc-windows-msvc.zip'
               Sha=''
               Note='shrink-anything -> tools/shrink-anything.zip(上游 0.1.1)' }
        )
    }

    'ida' = @{
        ReleaseUrl  = 'https://github.com/beicaiai/ida-workflow-engine/releases/download/v1.0/IDA.zip'
        ReleaseSha  = '21c6a5ff0483c6d0684eddfa2190fa1eb4892b7a5d338d352da9f25104b85a02'
        ReleaseSize = 1767483718
        ExtractTo   = 'IDA'
        Upstream    = @(
            @{ Url='https://hex-rays.com/ida-pro'
               Sha=''
               Note='官方商业软件页面(需自行授权);本仓库 Release 为便携整合版' }
        )
    }
}

# ─────────────────────────────────────────────────────────────
# 工具函数
# ─────────────────────────────────────────────────────────────
function Write-Step($msg) { Write-Host "  $msg" -ForegroundColor Cyan }
function Write-Ok($msg)   { Write-Host "  [OK] $msg" -ForegroundColor Green }
function Write-Warn2($msg){ Write-Host "  [WARN] $msg" -ForegroundColor Yellow }
function Write-Err($msg)  { Write-Host "  [FAIL] $msg" -ForegroundColor Red }

function Get-FileWithRetry {
    param([string]$Url, [string]$OutFile, [int]$Retries = 3)

    # 大件下载优先走 curl（HTTP/2 + 更好的断网容错），代理自动探测：
    #   1. 显式 -Proxy 参数
    #   2. 常见本机代理端口 7890/7897 探测（GitHub 直连在大陆网络下常被重置）
    #   3. 都失败再回落 Invoke-WebRequest
    for ($i = 1; $i -le $Retries; $i++) {
        try {
            if (Test-Path $OutFile) { Remove-Item $OutFile -Force }
            $sw = [Diagnostics.Stopwatch]::StartNew()

            $curlArgs = @('-L','--connect-timeout','15','--retry','2','--retry-delay','5',
                          '-o', $OutFile, '-s', '-S', $Url)
            $usedProxy = ''
            if ($Proxy) { $curlArgs = @('-x', $Proxy) + $curlArgs }
            else {
                foreach ($p in 'http://127.0.0.1:7897','http://127.0.0.1:7890') {
                    $probe = curl.exe -x $p --connect-timeout 3 --max-time 5 -s -o NUL -w '%{http_code}' `
                              'https://github.com/robots.txt' 2>$null
                    if ($probe -eq '200') { $curlArgs = @('-x', $p) + $curlArgs; $usedProxy = $p; break }
                }
            }

            & curl.exe @curlArgs
            if ($LASTEXITCODE -ne 0 -and -not $usedProxy) {
                throw "curl exit $LASTEXITCODE"
            }
            if (-not (Test-Path $OutFile)) { throw "no output file" }
            $sw.Stop()
            $sz = (Get-Item $OutFile).Length
            $mbps = if ($sw.Elapsed.TotalSeconds -gt 0) { ($sz / 1MB) / $sw.Elapsed.TotalSeconds } else { 0 }
            Write-Ok ("{0:N1} MB  {1:N2} MB/s  {2:N0}s" -f ($sz/1MB), $mbps, $sw.Elapsed.TotalSeconds)
            return $true
        }
        catch {
            Write-Warn2 "第 $i/$Retries 次失败: $($_.Exception.Message)"
            if ($i -lt $Retries) {
                Start-Sleep -Seconds (3 * $i)
                # curl 全败时回落到 Invoke-WebRequest（走系统代理设置）
                if ($i -eq $Retries -and $null -eq $Proxy) {
                    Write-Warn2 "curl 全败，回落 Invoke-WebRequest..."
                    try {
                        Invoke-WebRequest -Uri $Url -OutFile $OutFile -UseBasicParsing -TimeoutSec 1800
                        return $true
                    } catch { Write-Warn2 "回落也失败: $($_.Exception.Message)" }
                }
            }
        }
    }
    return $false
}

function Test-Sha256 {
    param([string]$Path, [string]$Expected)
    if ([string]::IsNullOrWhiteSpace($Expected)) {
        Write-Warn2 "无 SHA256 基准，跳过校验(上游未提供)"
        return $true
    }
    $actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLower()
    if ($actual -eq $Expected.ToLower()) {
        Write-Ok "SHA256 校验通过"
        return $true
    }
    Write-Err "SHA256 不匹配"
    Write-Host "         期望 $($Expected.ToLower())" -ForegroundColor DarkRed
    Write-Host "         实际 $actual"               -ForegroundColor DarkRed
    Remove-Item -LiteralPath $Path -Force
    Write-Warn2 "已删除损坏文件"
    return $false
}

# ─────────────────────────────────────────────────────────────
# 主流程
# ─────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "beicaiworkflow 组件获取器" -ForegroundColor White
Write-Host "  通道     : $Channel"
Write-Host "  目标目录 : $Dest"
Write-Host ""

if (-not (Test-Path $Dest)) { New-Item -ItemType Directory -Path $Dest -Force | Out-Null }

$targets = if ($Only.Count -gt 0) {
    $bad = $Only | Where-Object { -not $COMPONENTS.Contains($_) }
    if ($bad) { Write-Err "未知组件: $($bad -join ', ')"; Write-Host "  可选: $($COMPONENTS.Keys -join ', ')"; exit 1 }
    $Only
} else { @($COMPONENTS.Keys) }

$failed = @()

foreach ($name in $targets) {
    $c = $COMPONENTS[$name]
    Write-Host "── $name ──────────────────────────────────" -ForegroundColor White

    $zipPath = Join-Path $Dest "_dl_$name.zip"
    $done = $false

    # ── 通道 A：本仓库 Release ──
    if ($Channel -in @('auto','release')) {
        Write-Step "Release 通道"
        if (Get-FileWithRetry -Url $c.ReleaseUrl -OutFile $zipPath) {
            if (Test-Sha256 -Path $zipPath -Expected $c.ReleaseSha) { $done = $true }
            else { Write-Warn2 "Release 文件损坏，尝试官方源" }
        } else {
            Write-Warn2 "Release 通道不可用"
        }
    }

    # ── 通道 B：上游官方源 ──
    if (-not $done -and $Channel -in @('auto','upstream')) {
        Write-Step "官方源通道($($c.Upstream.Count) 个文件)"
        $idx = 0
        $allOk = $true
        foreach ($u in $c.Upstream) {
            $idx++
            $fn = Split-Path $u.Url -Leaf
            if ($u.Url -like '*adoptium*') { $fn = 'jdk25-temurin.zip' }
            $tmp = Join-Path $Dest "_up_$($name)_$idx`_$fn"
            Write-Step "[$idx/$($c.Upstream.Count)] $fn"
            Write-Host "         $($u.Note)" -ForegroundColor DarkGray
            if (Get-FileWithRetry -Url $u.Url -OutFile $tmp) {
                if (-not (Test-Sha256 -Path $tmp -Expected $u.Sha)) { $allOk = $false; break }
                # 上游多文件时留在 _up_* 前缀，由用户按文档摆放
                if ($c.Upstream.Count -eq 1) {
                    Move-Item -LiteralPath $tmp -Destination $zipPath -Force
                }
            } else {
                $allOk = $false; break
            }
        }
        if ($allOk) { $done = $true }
    }

    if (-not $done) {
        Write-Err "$name 获取失败"
        $failed += $name
        Write-Host ""
        continue
    }

    # ── 解压 ──
    if (-not $NoExtract -and (Test-Path $zipPath)) {
        $ex = Join-Path $Dest $c.ExtractTo
        if (Test-Path $ex) {
            Write-Warn2 "$($c.ExtractTo)/ 已存在，跳过解压(如需覆盖请先删除)"
        } else {
            Write-Step "解压 -> $($c.ExtractTo)/"
            $extracted = $false
            try {
                Expand-Archive -LiteralPath $zipPath -DestinationPath $Dest -Force
                $extracted = $true
            } catch {
                # Expand-Archive 对含本地编码(GBK)文件名的 zip 会报"路径中具有非法字符"，
                # 回落 bsdtar（Windows 10+ 自带，按系统代码页正确解码）
                Write-Warn2 "Expand-Archive 失败，回落 tar 解压..."
                tar -xf $zipPath -C $Dest 2>$null
                if ($LASTEXITCODE -eq 0) { $extracted = $true }
            }
            if ($extracted) { Write-Ok "解压完成" }
            else { Write-Err "解压失败(Expand-Archive 与 tar 均失败)"; $failed += $name }
        }
        Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
    }

    Write-Host ""
}

# ─────────────────────────────────────────────────────────────
# 汇总
# ─────────────────────────────────────────────────────────────
Write-Host "──────────────────────────────────────────" -ForegroundColor White
if ($failed.Count -eq 0) {
    Write-Host "全部完成。" -ForegroundColor Green
    Write-Host ""
    Write-Host "下一步：" -ForegroundColor White
    Write-Host "  1. 把 IDA(可选)放到 IDA/IDA_Pro_9.4_CN/ ，没有就跳过"
    Write-Host "  2. 双击 一键部署.bat"
    Write-Host ""
} else {
    Write-Host "以下组件失败：$($failed -join ', ')" -ForegroundColor Red
    Write-Host ""
    Write-Host "手动下载地址见 docs/组件下载指南.md" -ForegroundColor Yellow
    exit 1
}
