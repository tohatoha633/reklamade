@echo off
REM Python environment ni o'rnatish uchun Windows script

cd /d "%~dp0"

echo =================================
echo Telegram Bot Environment Setup
echo =================================

if not exist ".venv" (
    echo Virtual environment yaratilmoqda...
    python -m venv .venv
    if errorlevel 1 (
        echo Xato: Python topilmadi!
        echo Iltimos, Python-ni o'rnatib qayta urinib ko'ring.
        pause
        exit /b 1
    )
) else (
    echo Virtual environment allaqachon mavjud.
)

echo Virtual environment aktivlashtirilmoqda...
call .venv\Scripts\activate.bat

echo Paketlar o'natilmoqda...
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo Xato: Paketlar o'natilmadi!
    pause
    exit /b 1
)

echo.
echo ===================================
echo ✅ Setup muvaffaqiyatli yakunlandi!
echo ===================================
echo.
echo KEYINGI QADAM:
echo 1. reklama.py ni oching
echo 2. BOT_TOKEN va ADMIN_ID ni o'rnatishlar qo'ying
echo 3. run_bot.bat ni ishga tushiring YOKI
echo    run_bot_verbose.bat ni ishga tushiring (batafsil output uchun)
echo.
pause
