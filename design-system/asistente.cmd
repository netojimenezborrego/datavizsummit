@echo off
REM Doble clic: arranca el asistente de la demo con botones Ejecutar.
cd /d "%~dp0"
where python >nul 2>nul && (python asistente.py) || (py asistente.py)
pause
