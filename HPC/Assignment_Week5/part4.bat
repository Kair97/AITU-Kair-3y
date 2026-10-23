@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Part 4: broadcast =====
echo.
echo ^> mpiexec -n 4 broadcast.exe
"%MPIEXEC%" -n 4 broadcast.exe
echo.
pause
