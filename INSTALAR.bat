@echo off
cd /d "%~dp0"
python --version >nul 2>&1 || (echo Instala Python desde https://www.python.org/downloads/ marcando Add to PATH y vuelve a abrir este archivo. & pause & exit /b)
python -m pip install -U -r requirements.txt || (echo Fallo la instalacion. & pause & exit /b)
python descargar_audio_cel.py --instalar
pause
