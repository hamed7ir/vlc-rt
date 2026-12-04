@echo off
rem vlc rt kit 4, part 3: VLC with the skins2 interface (the "skinnable" one, its default skin). The clips in clips\
rem open as the playlist; play, pause, seek, change the volume, then close VLC. Its log goes to the results folder.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\skins\default.vlt) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-skins" set "OUT=results-skins"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-skins-%%i" set "OUT=results-skins-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\kit4-skins.log"
> "%LOG%" echo vlc rt kit 4 skins, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
echo.
echo VLC starts with its skins2 interface and the clips as the playlist. Try things, then close VLC.
echo Results: %CD%\%OUT%
echo.
start "" /wait bin\vlc.exe -I skins2 --ignore-config --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\vlc-skins.txt" "%CD%\clips"
>>"%LOG%" echo vlc exit code %errorlevel%
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Please send me the results folders, and tell me what worked and what did not.
pause
exit /b 0
