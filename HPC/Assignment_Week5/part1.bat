@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Part 1: processes and ranks =====
echo.
echo ^> mpiexec -n 1 hello_mpi.exe
"%MPIEXEC%" -n 1 hello_mpi.exe
echo.
echo ^> mpiexec -n 2 hello_mpi.exe
"%MPIEXEC%" -n 2 hello_mpi.exe
echo.
echo ^> mpiexec -n 4 hello_mpi.exe
"%MPIEXEC%" -n 4 hello_mpi.exe
echo.
pause
