@echo off
chcp 65001 >nul
echo ============================================
echo   游愿成真 · 启动全部服务
echo ============================================
echo.

REM --- 启动后端 ---
echo [启动后端] http://localhost:8000
start "游愿-后端" cmd /c "cd /d %~dp0backend && venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

REM --- 等后端就绪 ---
timeout /t 2 /nobreak >nul

REM --- 启动前端 ---
echo [启动前端] http://localhost:5173
start "游愿-前端" cmd /c "cd /d %~dp0frontend && npx vite --host"

echo.
echo ┌─────────────────────────────────────────┐
echo │  前端: http://localhost:5173             │
echo │  后端: http://localhost:8000             │
echo │  测试账号: 13812345678 / 123456         │
echo │                                         │
echo │  关闭此窗口不影响服务运行              │
echo └─────────────────────────────────────────┘
echo.
pause
