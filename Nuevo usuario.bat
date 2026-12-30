@echo off
chcp 65001 >nul
title GymTracker - Nueva persona
REM Asistente para darle GymTracker a otra persona. Guia: docs\NUEVO_USUARIO.md
cd /d "%~dp0"
python-engine\.venv\Scripts\python.exe -X utf8 python-engine\persona.py nueva
echo.
pause
