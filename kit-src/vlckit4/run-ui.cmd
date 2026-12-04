@echo off
rem vlc rt kit 4, part 2: VLC with its Qt interface. The clips in clips\ open as the playlist; play the ones with
rem subtitles (09, 10, 11) and look at the text, then use VLC as you like and close it. Its log (debug level) goes
rem to the results folder.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
for %%f in (bin\vlc.exe bin\libvlc.dll) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-ui" set "OUT=results-ui"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-ui-%%i" set "OUT=results-ui-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\kit4-ui.log"
> "%LOG%" echo vlc rt kit 4 ui, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
echo.
echo VLC starts with its interface and the clips as the playlist. Try things, then close VLC.
echo Results: %CD%\%OUT%
echo.
rem no time limit here: VLC runs until you close it. its own settings stay out of your profile (--ignore-config).
start "" /wait bin\vlc.exe --ignore-config --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\vlc-ui.txt" "%CD%\clips"
>>"%LOG%" echo vlc exit code %errorlevel%
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Now run-skins.cmd, or send me the results folders if you did that already.
pause
exit /b 0
