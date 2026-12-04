@echo off
rem vlc rt kit 1: does our VLC 3.0.24 play local files on the tablet? One script, nothing to choose.
rem Every file in clips\ plays once in a window with the hardware decoder (VLC's default), then once in software.
rem No interface yet (the Qt UI comes later): each clip just plays to its end and the window closes.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
rem without PWD, vlc --version/--list open their own console window and wait for RETURN (vlc's Cygwin check)
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results" set "OUT=results"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-%%i" set "OUT=results-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\kit1.log"
> "%LOG%" echo vlc rt kit 1, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt kit 1. Each clip in clips\ plays twice (hardware decoding, then software).
echo Watch the first rounds: is the picture smooth, is there sound? Then leave it running.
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
echo Done. Please send me the whole %OUT% folder.
pause
exit /b 0

:clip
set "F=%~1"
set "N=%~n1"
echo %N%: hardware decoding
>>"%LOG%" echo.
>>"%LOG%" echo == %~nx1 hw
bin\kitrun.exe 180 bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\%N%-hw.txt" "%F%" >> "%LOG%" 2>&1
echo %N%: software decoding
>>"%LOG%" echo == %~nx1 sw
bin\kitrun.exe 180 bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\%N%-sw.txt" --avcodec-hw=none "%F%" >> "%LOG%" 2>&1
exit /b 0
