@echo off
rem Locate Efinity (and the RISC-V IDE unless NO_IDE=1), then run Efinity's setup.bat.
rem Override with EFINITY_DIR / RISCV_IDE / OPENOCD; otherwise the newest under C:\Efinity is used.
if not defined EFINITY_DIR for /d %%d in (C:\Efinity\20*) do set "EFINITY_DIR=%%d"
if not exist "%EFINITY_DIR%\bin\setup.bat" (echo FAIL: Efinity not found; set EFINITY_DIR & exit /b 1)
call "%EFINITY_DIR%\bin\setup.bat" >nul
set "EFX_PY=%EFINITY_DIR%\python311\bin\python.exe"
rem The IP Manager (SoC generation) needs EFINITY_USER_DIR; the GUI keeps it in %LOCALAPPDATA%\efinity\user_dir.ini.
if not defined EFINITY_USER_DIR set "EFINITY_USER_DIR=%USERPROFILE%\.efinity"
echo EFINITY_DIR=%EFINITY_DIR%
if "%NO_IDE%"=="1" exit /b 0
if not defined RISCV_IDE for /d %%d in (C:\Efinity\efinity-riscv-ide-*) do set "RISCV_IDE=%%d"
if not exist "%RISCV_IDE%\toolchain\bin" (echo FAIL: RISC-V IDE not found; set RISCV_IDE & exit /b 1)
set "PATH=%RISCV_IDE%\toolchain\bin;%RISCV_IDE%\build_tools\bin;%PATH%"
echo RISCV_IDE=%RISCV_IDE%
if not defined OPENOCD for /r "%RISCV_IDE%\openocd" %%f in (openocd.exe) do if exist "%%f" set "OPENOCD=%%f"
if defined OPENOCD (echo OPENOCD=%OPENOCD%) else (echo WARN: openocd.exe not found under %RISCV_IDE%\openocd; jtag_read.py needs OPENOCD)
exit /b 0
