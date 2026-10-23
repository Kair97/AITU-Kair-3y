@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Part 1: second run with 4 processes =====
echo.
echo ^> mpiexec -n 4 hello_mpi.exe
"%MPIEXEC%" -n 4 hello_mpi.exe
echo.
pause
