# PowerShell脚本 - 自动激活虚拟环境并运行

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "  Universal Game Vision System" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# 检查虚拟环境是否存在
if (-not (Test-Path "venv")) {
    Write-Host "[错误] 虚拟环境不存在！" -ForegroundColor Red
    Write-Host "请先创建虚拟环境: python -m venv venv" -ForegroundColor Yellow
    Read-Host "按任意键退出"
    exit 1
}

# 激活虚拟环境
Write-Host "[1/2] 激活虚拟环境..." -ForegroundColor Green
& "venv\Scripts\Activate.ps1"

if ($LASTEXITCODE -ne 0) {
    Write-Host "[错误] 虚拟环境激活失败！" -ForegroundColor Red
    Read-Host "按任意键退出"
    exit 1
}

Write-Host "[2/2] 虚拟环境已激活" -ForegroundColor Green
Write-Host ""

# 显示Python信息
python --version
Write-Host ""

# 运行指定的脚本
$command = $args[0]

if (-not $command) {
    Write-Host "用法: .\run.ps1 [脚本名]" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "可用的脚本:" -ForegroundColor Cyan
    Write-Host "  .\run.ps1 check       - 环境检查"
    Write-Host "  .\run.ps1 demo        - 功能演示"
    Write-Host "  .\run.ps1 test        - 导入测试"
    Write-Host "  .\run.ps1 help        - 查看帮助"
    Write-Host ""
    Write-Host "或直接运行命令:" -ForegroundColor Cyan
    Write-Host "  .\run.ps1 python src/main.py poker -h"
    Read-Host "按任意键退出"
    exit 0
}

switch ($command) {
    "check" { python check_environment.py }
    "demo"  { python demo.py }
    "test"  { python test_import.py }
    "help"  { python src/main.py -h }
    "python" {
        # 传递所有参数给python
        $pythonArgs = $args[1..($args.Length-1)]
        python @pythonArgs
    }
    default {
        Write-Host "[错误] 未知命令: $command" -ForegroundColor Red
        Write-Host "运行 '.\run.ps1' 查看可用命令" -ForegroundColor Yellow
    }
}

Read-Host "按任意键退出"
