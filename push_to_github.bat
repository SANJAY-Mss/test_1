@echo off
REM Git wrapper script using GitHub Desktop's Git installation

set GIT_PATH=C:\Users\SANJAY\AppData\Local\GitHubDesktop\app-3.5.4\resources\app\git\cmd\git.exe

echo Initializing Git repository...
"%GIT_PATH%" init

echo.
echo Adding all files...
"%GIT_PATH%" add .

echo.
echo Committing changes...
"%GIT_PATH%" commit -m "Initial commit - ReportGuard application"

echo.
echo Adding remote repository...
"%GIT_PATH%" remote add origin https://github.com/SANJAY-Mss/test_1.git

echo.
echo Pushing to GitHub...
"%GIT_PATH%" push -u origin main

echo.
echo Done!
pause
