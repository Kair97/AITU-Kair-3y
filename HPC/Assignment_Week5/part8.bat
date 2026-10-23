@echo off
cd /d "%~dp0"
call setup_env.bat
cd bin
echo ===== Part 8: execution time, N = 2000000000 =====
echo Logical processors on this laptop: %NUMBER_OF_PROCESSORS%
echo.
echo ^> mpiexec -n 1 parallel_sum.exe 2000000000
"%MPIEXEC%" -n 1 parallel_sum.exe 2000000000
echo.
echo ^> mpiexec -n 2 parallel_sum.exe 2000000000
"%MPIEXEC%" -n 2 parallel_sum.exe 2000000000
echo.
echo ^> mpiexec -n 4 parallel_sum.exe 2000000000
"%MPIEXEC%" -n 4 parallel_sum.exe 2000000000
echo.
pause
