@echo off
setlocal
cd /d "%~dp0"
call setup_env.bat

if not defined GPP goto :nogpp
if not exist "%MSMPI_INC%mpi.h" goto :nosdk
if not exist "%MPIEXEC%" goto :noruntime

echo Compiler: %GPP%
echo MS-MPI:   %MSMPI_INC%
echo.
if not exist bin mkdir bin
set FAILED=0
for %%F in (hello_mpi rank_work send_receive broadcast parallel_sum scatter_gather) do call :compile %%F
echo.
if "%FAILED%"=="0" goto :ok
echo SOME PROGRAMS FAILED - see the errors above.
goto :end
:ok
echo ALL 6 PROGRAMS BUILT OK. Now run part1.bat ... part8.bat
goto :end

:compile
echo g++ -std=c++11 -O2 code\%1.cpp -o bin\%1.exe -lmsmpi
"%GPP%" -std=c++11 -O2 "code\%1.cpp" -o "bin\%1.exe" -I"%MSMPI_INC%." -I"%MSMPI_INC%x64" -L"%MSMPI_LIB64%." -lmsmpi
if errorlevel 1 set FAILED=1
goto :eof

:nogpp
echo ERROR: g++ was not found. Install Dev-C++ or MSYS2, or add g++ to PATH.
goto :end
:nosdk
echo ERROR: MS-MPI SDK not found. Install msmpisdk.msi, then close and reopen VS Code.
goto :end
:noruntime
echo ERROR: MS-MPI runtime not found. Install msmpisetup.exe, then close and reopen VS Code.
goto :end
:end
endlocal
pause
