@echo off
rem ---- finds g++ and Microsoft MPI (used by build.bat and the run scripts) ----
if not defined MSMPI_INC set "MSMPI_INC=C:\Program Files (x86)\Microsoft SDKs\MPI\Include\"
if not defined MSMPI_LIB64 set "MSMPI_LIB64=C:\Program Files (x86)\Microsoft SDKs\MPI\Lib\x64\"
if not defined MSMPI_BIN set "MSMPI_BIN=C:\Program Files\Microsoft MPI\Bin\"
set "MPIEXEC=%MSMPI_BIN%mpiexec.exe"

set "GPP="
if not defined GPP if exist "C:\Program Files (x86)\Embarcadero\Dev-Cpp\TDM-GCC-64\bin\g++.exe" set "GPP=C:\Program Files (x86)\Embarcadero\Dev-Cpp\TDM-GCC-64\bin\g++.exe"
if not defined GPP if exist "C:\Program Files\Embarcadero\Dev-Cpp\TDM-GCC-64\bin\g++.exe" set "GPP=C:\Program Files\Embarcadero\Dev-Cpp\TDM-GCC-64\bin\g++.exe"
if not defined GPP for %%G in (g++.exe) do if not "%%~$PATH:G"=="" set "GPP=%%~$PATH:G"
if not defined GPP if exist "C:\Program Files (x86)\Dev-Cpp\TDM-GCC-64\bin\g++.exe" set "GPP=C:\Program Files (x86)\Dev-Cpp\TDM-GCC-64\bin\g++.exe"
if not defined GPP if exist "C:\Program Files\Dev-Cpp\TDM-GCC-64\bin\g++.exe" set "GPP=C:\Program Files\Dev-Cpp\TDM-GCC-64\bin\g++.exe"
if not defined GPP if exist "%LOCALAPPDATA%\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin\g++.exe" set "GPP=%LOCALAPPDATA%\Microsoft\WinGet\Packages\BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe\mingw64\bin\g++.exe"
if not defined GPP if exist "C:\msys64\ucrt64\bin\g++.exe" set "GPP=C:\msys64\ucrt64\bin\g++.exe"
if not defined GPP if exist "C:\msys64\mingw64\bin\g++.exe" set "GPP=C:\msys64\mingw64\bin\g++.exe"
if defined GPP for %%D in ("%GPP%") do set "PATH=%%~dpD;%PATH%"
