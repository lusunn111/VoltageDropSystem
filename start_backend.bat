@echo off
echo ==========================================
echo      Voltage Drop System - 启动脚本
echo ==========================================

:: 1. 获取当前脚本所在的目录，确保路径正确
cd /d %~dp0

:: 2. 启动 .NET Core 后端 (新窗口)
echo [1/2] 正在启动 ASP.NET Core 后端...
:: start "窗口标题" 命令
start "Backend-Core (.NET)" cmd /k "cd backend-core && dotnet run"

:: 3. 启动 Python 计算服务 (新窗口)
echo [2/2] 正在启动 Python 计算服务...
:: 注意：这里假设你的 python 命令已添加到环境变量
:: 如果你是 Anaconda 环境，可能需要改为调用 conda 的 python 路径
start "Backend-Calc (Python)" cmd /k "cd backend-calc && python main.py"

echo.
echo ✅ 服务已在后台启动，请勿关闭弹出的黑框窗口！
echo.
pause