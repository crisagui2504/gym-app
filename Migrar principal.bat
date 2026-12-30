@echo off
chcp 65001 >nul
title GymTracker - Migrar perfil principal (rodrigo) a Cloudflare
cd /d "%~dp0"
python-engine\.venv\Scripts\python.exe -X utf8 python-engine\migrar_principal.py migrar
echo.
pause
