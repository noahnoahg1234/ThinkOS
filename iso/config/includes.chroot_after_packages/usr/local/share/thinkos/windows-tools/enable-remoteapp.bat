@echo off
rem ThinkOS: turn on Remote Desktop and RemoteApp so ThinkOS can show Windows programs.
rem Right-click this file and choose "Run as administrator".
net session >nul 2>&1
if errorlevel 1 (
  echo Please right-click enable-remoteapp.bat and choose "Run as administrator".
  pause
  exit /b 1
)
reg import "%~dp0enable-remoteapp.reg"
netsh advfirewall firewall set rule group="@FirewallAPI.dll,-28752" new enable=Yes >nul
if errorlevel 1 netsh advfirewall firewall set rule group="Remote Desktop" new enable=Yes
echo.
echo Done. Restart Windows, then use "Windows Desktop" or any Windows program from ThinkOS.
pause
