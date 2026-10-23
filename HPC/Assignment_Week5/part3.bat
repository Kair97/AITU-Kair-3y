@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Part 3: send and receive =====
echo.
echo ^> mpiexec -n 2 send_receive.exe
"%MPIEXEC%" -n 2 send_receive.exe
echo.
pause
