@echo off
REM 自动激活虚拟环境并运行脚本

echo ====================================
echo   Universal Game Vision System
echo ====================================
echo.

REM 检查虚拟环境是否存在
if not exist venv (
    echo [错误] 虚拟环境不存在！
    echo 请先创建虚拟环境: python -m venv venv
    pause
    exit /b 1
)

REM 激活虚拟环境
echo [1/2] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查激活是否成功
if errorlevel 1 (
    echo [错误] 虚拟环境激活失败！
    pause
    exit /b 1
)

echo [2/2] 虚拟环境已激活
echo.

REM 显示Python信息
python --version
echo.

REM 运行指定的脚本
if "%1"=="" (
    echo 用法: run.bat [脚本名]
    echo.
    echo 🌟 推荐使用:
    echo   run.bat web         - 启动统一Web界面 ⭐（上传+拍照+实时）
    echo.
    echo 📋 其他命令:
    echo   run.bat check       - 环境检查
    echo   run.bat test        - 运行测试
    echo   run.bat demo        - 功能演示
    echo   run.bat help        - 查看帮助
    echo.
    echo 📝 运行示例:
    echo   run.bat poker       - 扑克牌示例
    echo   run.bat mahjong     - 麻将示例
    echo   run.bat chess       - 象棋示例
    echo.
    echo 💻 直接运行命令:
    echo   run.bat python src/main.py poker -h
    pause
    exit /b 0
)

if "%1"=="check" (
    python check_environment.py
) else if "%1"=="demo" (
    python demo.py
) else if "%1"=="test" (
    python test_import.py
) else if "%1"=="web" (
    echo.
    echo ====================================
    echo   启动统一Web界面 v1.2.0
    echo   Unified Web UI (Upload + Snapshot + Realtime)
    echo ====================================
    echo.
    python -c "import gradio" 2>nul
    if errorlevel 1 (
        echo [提示] 正在安装Gradio...
        pip install gradio
    )
    echo.
    echo 🌟 支持三种模式:
    echo   📤 图片上传
    echo   📸 摄像头拍照
    echo   📹 实时检测
    echo.
    echo 💡 访问: http://localhost:7860
    echo 按 Ctrl+C 停止服务器
    echo.
    python web_ui_unified.py
) else if "%1"=="help" (
    python src/main.py -h
) else if "%1"=="poker" (
    python examples/example_poker.py
) else if "%1"=="mahjong" (
    python examples/example_mahjong.py
) else if "%1"=="chess" (
    python examples/example_chess.py
) else if "%1"=="python" (
    REM 传递所有参数给python
    python %2 %3 %4 %5 %6 %7 %8 %9
) else (
    echo [错误] 未知命令: %1
    echo 运行 'run.bat' 查看可用命令
)

pause
