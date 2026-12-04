@echo off
rem vlc rt pgo kit, part 2 (by hand, about 10 minutes): the counting vlc with its Qt interface, then with the
rem skins2 interface. the counts go into their own results folder (results-ui\vlc-<module id>.profraw), the
rem same way as part 1. vlc's settings are not read or saved (--ignore-config).
rem (no parenthesized blocks around paths: a folder like "New folder (2)" would end them early)
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
rem without PWD, vlc can open its own console window and wait (vlc's Cygwin check)
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll clips\01_h264-aac_mp4.mp4) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-ui" set "OUT=results-ui"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-ui-%%i" set "OUT=results-ui-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "R=%CD%\%OUT%"
set "LOG=%R%\ui.log"
set "LLVM_PROFILE_FILE=%R%\vlc-%%m.profraw"
> "%LOG%" echo vlc rt pgo kit, part 2, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
echo.
echo vlc rt pgo kit, part 2: the interface tour. VLC opens with the clips as its playlist. Please do this:
echo  1. Play 01_h264-aac_mp4 (double-click it). Pause, play, drag the time bar, change the volume.
echo  2. Double-click the video for full screen, then double-click again to go back.
echo  3. Tools, Effects and Filters: move some equalizer sliders, tick Adjust Image under Video Effects. Close.
echo  4. Tools, Media Information: look at every tab. Close.
echo  5. Tools, Preferences: click every icon at the top, then All at the bottom left and a few items. Cancel.
echo  6. Media, Open File: Cancel. Media, Open Network Stream: Cancel.
echo  7. Playback, Speed: Faster, then Normal Speed. Video, Take Snapshot.
echo  8. View: Playlist off and on again. View, Minimal Interface, then back: Ctrl+H, or press and hold on the
echo     window, View, Minimal Interface.
echo  9. Play some other clips from the playlist, the subtitle ones too: 09 and 10.
echo Then close VLC. The steps are in README.txt too.
echo Results: %R%
echo.
pause
start "" /wait bin\vlc.exe --ignore-config --no-qt-privacy-ask --log-verbose=1 --file-logging "--logfile=%R%\vlc-qt.txt" "%CD%\clips"
>>"%LOG%" echo qt: vlc exit code %errorlevel%
echo.
echo Now VLC's skinnable interface (skins2) with clip 01: play, pause, drag its time bar, open its playlist and
echo equalizer if the skin has buttons for them, then close it (x at the top right).
echo.
pause
start "" /wait bin\vlc.exe -I skins2 --ignore-config --log-verbose=1 --file-logging "--logfile=%R%\vlc-skins2.txt" "%CD%\clips\01_h264-aac_mp4.mp4"
>>"%LOG%" echo skins2: vlc exit code %errorlevel%
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Please send me the results-pgo and results-ui folders.
pause
exit /b 0
