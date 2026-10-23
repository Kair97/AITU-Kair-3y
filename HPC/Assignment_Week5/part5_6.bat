@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Parts 5 and 6: parallel sum and reduction =====
echo.
echo ^> mpiexec -n 4 parallel_sum.exe
"%MPIEXEC%" -n 4 parallel_sum.exe
echo.
pause
