@echo off
REM Bot ini ishga tushirish va xatolarni ko'rish uchun Windows script
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    echo.
    echo ===================================
    echo Bot ishga tushurilmoqda...
    echo Ctrl+C bosganda botni to'xtatasiz
    echo ===================================
    echo.
    .venv\Scripts\python.exe reklama.py
) else (
    echo Xato: Virtual environment topilmadi!
    echo Iltimos, setup_env.bat ni birinchi ishga tushiring.
    pause
)
