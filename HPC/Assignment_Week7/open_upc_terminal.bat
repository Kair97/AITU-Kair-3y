@echo off
rem Opens a Cygwin terminal inside the upc folder. Berkeley UPC (upcc, upcrun) is in PATH via ~/.bashrc.
if not exist "C:\Users\orynb\cygwin64\bin\mintty.exe" (
  echo Cygwin not found in C:\Users\orynb\cygwin64 - see README.txt
  pause
  exit /b 1
)
cd /d "%~dp0upc"
set CHERE_INVOKING=1
start "" "C:\Users\orynb\cygwin64\bin\mintty.exe" -t "UPC - HPC Week 7" /bin/bash -l
