@echo off
rem vlc rt kit 3, part 1 (automatic, about 6 minutes): every clip in clips\ plays once to its end with VLC's
rem defaults, logged, so it compares with kits 1 and 2. This build: the Qt interface linked in, the 10-bit
rem display fix (8-bit YUV surface, the GPU does the colour step) and the PGO FFmpeg with the 12-01 HEVC profile.
rem The window here is VLC's plain video window (-I dummy); run-ui.cmd starts the real interface.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
rem without PWD, vlc --version/--list open their own console window and wait for RETURN (vlc's Cygwin check)
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-auto" set "OUT=results-auto"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-auto-%%i" set "OUT=results-auto-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\kit3-auto.log"
> "%LOG%" echo vlc rt kit 3 auto, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt kit 3, part 1: each clip in clips\ plays once. Watch: is the picture smooth, is there sound?
echo Results: %CD%\%OUT%
echo.
>>"%LOG%" echo.
>>"%LOG%" echo == version
bin\kitrun.exe 60 bin\vlc.exe --version > "%OUT%\version.txt" 2>&1
type "%OUT%\version.txt" | find "kitrun:" >> "%LOG%"
>>"%LOG%" echo == module list
bin\kitrun.exe 120 bin\vlc.exe --list > "%OUT%\modules.txt" 2>&1
type "%OUT%\modules.txt" | find "kitrun:" >> "%LOG%"
for %%f in ("clips\*") do if /i not "%%~nxf"=="README.txt" call :clip "%%f"
>>"%LOG%" echo.
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Now run-ui.cmd, then send me both results folders.
pause
exit /b 0

:clip
set "F=%~1"
set "N=%~n1"
echo %N%
>>"%LOG%" echo.
>>"%LOG%" echo == %~nx1
bin\kitrun.exe 240 bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\%N%.txt" "%F%" >> "%LOG%" 2>&1
exit /b 0
