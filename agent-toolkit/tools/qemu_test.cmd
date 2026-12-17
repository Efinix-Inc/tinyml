@echo off
rem Usage: qemu_test.cmd <test.c> <source.c> [...] [-I <dir>]   (see qemu_test.py)
rem Runs a hardware-free C test on QEMU with the Efinix RISC-V IDE toolchain; no board or PC compiler needed.
setlocal
call "%~dp0env.cmd" || exit /b 1
"%EFX_PY%" "%~dp0qemu_test.py" %*
