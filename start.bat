@echo off
REM ===================================================
REM Windows 快速启动脚本（开发环境）
REM ===================================================

echo.
echo ============================================================
echo           毕业生就业管理系统 - 快速启动
echo ============================================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)
echo [✓] Python 已安装

REM 检查 Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [警告] 未检测到 Node.js，前端功能将无法使用
    echo [提示] 请安装 Node.js 18+: https://nodejs.org/
) else (
    echo [✓] Node.js 已安装
)

REM 检查 MySQL
echo.
echo [检查] MySQL 服务状态...
sc query MySQL80 | find "RUNNING" >nul 2>&1
if errorlevel 1 (
    echo [警告] MySQL 服务未运行
    echo [提示] 请启动 MySQL: net start MySQL80
) else (
    echo [✓] MySQL 服务已启动
)

echo.
echo ============================================================
echo                    启 动 后 端
echo ============================================================
echo.

cd backend

REM 激活虚拟环境
if exist .venv\Scripts\activate.bat (
    echo [信息] 激活虚拟环境...
    call .venv\Scripts\activate.bat
) else (
    echo [信息] 创建虚拟环境...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    echo [信息] 安装依赖...
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
)

REM 启动 Flask
echo.
echo [信息] 启动 Flask 开发服务器...
echo [访问地址] http://localhost:5000
echo [API 文档] http://localhost:5000/api/docs
echo.
echo [提示] 按 Ctrl+C 停止后端服务
echo.

start cmd /k "python wsgi.py"

echo.
echo [✓] 后端已启动！
echo.

timeout /t 3 /nobreak >nul

cd ..
cd frontend

echo.
echo ============================================================
echo                    启 动 前 端
echo ============================================================
echo.

REM 检查 node_modules
if not exist node_modules (
    echo [信息] 安装前端依赖...
    call npm install
)

REM 启动 Vite
echo [信息] 启动 Vue 开发服务器...
echo [访问地址] http://localhost:3000
echo.
echo [提示] 按 Ctrl+C 停止前端服务
echo.

start cmd /k "npm run dev"

echo.
echo [✓] 前端已启动！
echo.

echo ============================================================
echo                    系 统 已 启 动
echo ============================================================
echo.
echo 后端地址：http://localhost:5000
echo 前端地址：http://localhost:3000
echo.
echo 默认账号:
echo   学生：student1 / 123456
echo   辅导员：counselor1 / 123456
echo   院系管理员：department1 / 123456
echo   超级管理员：admin / admin123
echo.
echo 浏览器将自动打开登录页面...
echo.

timeout /t 5 /nobreak >nul
start http://localhost:3000/login

pause
