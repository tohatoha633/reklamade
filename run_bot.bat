@echo off
REM Bot ini ishga tushirish uchun Windows script
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    echo Bot ishga tushurilmoqda...
    .venv\Scripts\python.exe reklama.py
) else (
    echo Xato: Virtual environment topilmadi!
    echo Iltimos, setup_env.bat ni birinchi ishga tushiring.
    pause
)
