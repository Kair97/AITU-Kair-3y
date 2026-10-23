@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Part 2: different work for different processes =====
echo.
echo ^> mpiexec -n 4 rank_work.exe
"%MPIEXEC%" -n 4 rank_work.exe
echo.
pause
