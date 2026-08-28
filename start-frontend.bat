@echo off
chcp 65001 >nul
echo ============================================
echo   游愿成真 · 前端开发服务器
echo ============================================
echo.

cd /d "%~dp0frontend"

echo [1/2] 检查依赖...
if not exist "node_modules\.package-lock.json" (
    echo     安装依赖中...
    npm install --legacy-peer-deps
)

echo [2/2] 启动 Vite 开发服务器...
echo.
echo ┌─────────────────────────────────────┐
echo │  前端: http://localhost:5173        │
echo │  后端: http://localhost:8000        │
echo │  测试账号: 13812345678 / 123456    │
echo └─────────────────────────────────────┘
echo.
npx vite --host
pause
