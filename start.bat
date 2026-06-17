@echo off
chcp 65001 >nul
title 数据售后服务体系系统

echo ============================================
echo    数据售后服务体系系统 - 一键启动
echo ============================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未安装 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查 Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未安装 Node.js，请先安装 Node.js 16+
    pause
    exit /b 1
)

REM 安装后端依赖
echo [1/4] 安装后端依赖...
cd /d "%~dp0backend"
pip install -r requirements.txt -q

REM 安装前端依赖
echo [2/4] 安装前端依赖...
cd /d "%~dp0frontend"
if not exist "node_modules" (
    call npm install
) else (
    echo      前端依赖已安装，跳过
)

REM 打包前端
echo [3/4] 打包前端...
call npm run build

REM 启动后端服务
echo [4/4] 启动服务...
echo.
echo ============================================
echo    系统已启动！
echo    请在浏览器中打开: http://127.0.0.1:5000
echo    默认账号: admin
echo    默认密码: admin123
echo    按 Ctrl+C 停止服务
echo ============================================
echo.
cd /d "%~dp0backend"
python run.py

pause
