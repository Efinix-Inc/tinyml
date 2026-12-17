@echo off
rem Usage: gen_soc.cmd <project-folder> [--set KEY=VALUE ...]
rem Generate the Sapphire SoC (RTL + BSP) from <project>\ip\*Sapphire*\settings.json in one command.
rem --set changes SoC parameters first (see gen_sapphire.py), e.g. --set DDR=0 OCRSize=32768
setlocal
if "%~1"=="" (echo usage: gen_soc.cmd ^<project-folder^> [--set KEY=VALUE ...] & exit /b 2)
set "NO_IDE=1"
call "%~dp0env.cmd" || exit /b 1
rem %* keeps KEY=VALUE intact (%1..%9 would split at =)
"%EFX_PY%" "%~dp0gen_sapphire.py" %*
