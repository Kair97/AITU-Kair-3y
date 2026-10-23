@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Part 7: scatter and gather =====
echo.
echo ^> mpiexec -n 4 scatter_gather.exe
"%MPIEXEC%" -n 4 scatter_gather.exe
echo.
pause
