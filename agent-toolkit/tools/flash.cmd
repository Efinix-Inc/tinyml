@echo off
rem Usage: flash.cmd <project-folder> <app> [--fw-addr 0x380000] [--expect "text"] [--no-flash]
setlocal
if "%~2"=="" (echo usage: flash.cmd ^<project-folder^> ^<app^> [--fw-addr ADDR] [--expect TEXT] [--no-flash] & exit /b 2)
set "NO_IDE=1"
call "%~dp0env.cmd" || exit /b 1
"%EFX_PY%" "%~dp0flash.py" %*
