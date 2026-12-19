@echo off
rem SVV Assignment 1 - live demo. Double-click to run. Press any key to go to the next step.
cd /d "%~dp0"
rem Use the AITU virtual environment (Desktop\AITU\.venv), not the global Python
set "PY=%~dp0..\..\.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo AITU venv not found at %PY%
  pause
  exit /b 1
)
cls
echo ==============================================================
echo  SVV Assignment 1 - Kairzhan Orynbek, IT-2404
echo ==============================================================
echo.
echo STEP 1 (Task 3): Python version
echo   Command: python --version
echo.
"%PY%" --version
echo.
pause

echo.
echo ==============================================================
echo STEP 2 (Task 3): Reproduce the reported failure
echo   Input:    active account, 7 days, 0 loans, 1 unit
echo   EXPECTED: (True, 'APPROVED')   because R2 allows 1 to 7 days inclusive
echo   Command:  python -c "import booking; print(booking.evaluate_booking(True,7,0,1))"
echo.
echo   ACTUAL:
"%PY%" -c "import booking; print(booking.evaluate_booking(True,7,0,1))"
echo.
echo   Result: failure reproduced. Cause: line 12 uses ">= 7" (finding F1).
echo.
pause

echo.
echo ==============================================================
echo STEP 3 (Task 1): Boundary check for duration - only 7 is wrong
echo.
"%PY%" -c "import booking; [print('  days =', d, '->', booking.evaluate_booking(True,d,0,1)) for d in (0,1,6,7,8)]"
echo.
pause

echo.
echo ==============================================================
echo STEP 4 (Task 1, finding F2): user with 2 active loans gets a 3rd
echo   EXPECTED: (False, 'LIMIT_REACHED')   because R4 says "two or more" must be rejected
echo.
echo   ACTUAL:
"%PY%" -c "import booking; print('  ', booking.evaluate_booking(True,3,2,1))"
echo.
echo   Result: approved by mistake. Cause: line 15 uses "> 2" instead of ">= 2".
echo.
pause

echo.
echo ==============================================================
echo STEP 5 (Task 1): Request where two rules apply (Q1)
echo   Input: active, 5 days, 2 loans, 0 units  -^> R3 (no stock) and R4 (limit) both apply
echo.
echo   ACTUAL:
"%PY%" -c "import booking; print('  ', booking.evaluate_booking(True,5,2,0))"
echo.
echo   OUT_OF_STOCK is not in the caller's list (it knows NO_STOCK), so the student
echo   would see only a generic rejection message (finding F3, predicted from the contract).
echo.
pause

echo.
echo ==============================================================
echo STEP 6 (Task 4): Static analysis with Ruff
echo   Command: python -m ruff check --isolated --select F841 booking.py
echo.
"%PY%" -m ruff --version
"%PY%" -m ruff check --isolated --select F841 booking.py
echo.
echo   Ruff found the unused variable loan_days (line 7), but NOT the real bug on line 12.
echo.
pause

echo.
echo ==============================================================
echo STEP 7 (Task 5): Verify the priority correction (copy with "> 7")
echo.
"%PY%" -c "import booking_r2_fix as f; [print('  days =', d, '->', f.evaluate_booking(True,d,0,1)) for d in (0,1,6,7,8)]"
echo.
echo   7 days is now APPROVED, 0 and 8 still rejected. The fix works.
echo.
echo ==============================================================
echo  Demo finished.
echo ==============================================================
pause
