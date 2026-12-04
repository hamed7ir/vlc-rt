@echo off
rem vlc rt kit 4, part 1 (automatic, about 8 minutes): the libraries. Every clip in clips\ plays once to its end
rem with VLC's defaults, logged; each clip's name says which library it is for. Then three short checks: lua
rem (dumpmeta prints the mp3's tags), the goom visualization, and the module list.
rem The window here is VLC's plain video window (-I dummy); run-ui.cmd and run-skins.cmd start the interfaces.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
rem without PWD, vlc --version/--list open their own console window and wait for RETURN (vlc's Cygwin check)
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe bin\lua\intf\dumpmeta.luac) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-auto" set "OUT=results-auto"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-auto-%%i" set "OUT=results-auto-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\kit4-auto.log"
> "%LOG%" echo vlc rt kit 4 auto, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt kit 4, part 1: each clip in clips\ plays once. Watch and listen: picture, sound, subtitles?
echo Results: %CD%\%OUT%
echo.
>>"%LOG%" echo.
>>"%LOG%" echo == version
bin\kitrun.exe 60 bin\vlc.exe --version > "%OUT%\version.txt" 2>&1
type "%OUT%\version.txt" | find "kitrun:" >> "%LOG%"
>>"%LOG%" echo == module list
bin\kitrun.exe 120 bin\vlc.exe --list > "%OUT%\modules.txt" 2>&1
type "%OUT%\modules.txt" | find "kitrun:" >> "%LOG%"
for %%f in ("clips\*") do call :clip "%%f"
echo lua: dumpmeta
>>"%LOG%" echo.
>>"%LOG%" echo == lua dumpmeta
bin\kitrun.exe 60 bin\vlc.exe -I luaintf --lua-intf dumpmeta -V dummy -A dummy --no-video-title-show --ignore-config --verbose=2 --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\lua-dumpmeta.txt" "clips\05_mp3_mpg123-taglib.mp3" > "%OUT%\lua-dumpmeta-stdout.txt" 2>&1
type "%OUT%\lua-dumpmeta-stdout.txt" | find "kitrun:" >> "%LOG%"
echo goom: 15 seconds of the mp3 with the goom visualization
>>"%LOG%" echo.
>>"%LOG%" echo == goom
bin\kitrun.exe 60 bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --run-time=15 --audio-visual=goom --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\goom.txt" "clips\05_mp3_mpg123-taglib.mp3" >> "%LOG%" 2>&1
>>"%LOG%" echo.
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Now run-ui.cmd and run-skins.cmd, then send me the results folders.
pause
exit /b 0

:clip
set "F=%~1"
set "N=%~n1"
rem subtitles and the playlist's own entries are not clips of their own
if /i "%~x1"==".srt" exit /b 0
if /i "%~nx1"=="README.txt" exit /b 0
echo %~nx1
>>"%LOG%" echo.
>>"%LOG%" echo == %~nx1
bin\kitrun.exe 240 bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\%N%.txt" "%F%" >> "%LOG%" 2>&1
exit /b 0
