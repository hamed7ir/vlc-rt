@echo off
rem vlc rt kit 5, part 2: VLC with its Qt interface and the clips. Things to look at: View > Playlist, "Local
rem Network" on the left (Universal Plug'n'Play lists media servers on your network, Bonjour/mDNS lists Chromecasts
rem and similar), Media > Open Network Stream (http, https, rtsp, smb, nfs, sftp if you have servers). Then close
rem VLC. (the translations: run-lang.cmd)
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
for %%f in (bin\vlc.exe bin\libvlc.dll) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-ui" set "OUT=results-ui"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-ui-%%i" set "OUT=results-ui-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\kit5-ui.log"
> "%LOG%" echo vlc rt kit 5 ui, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
echo.
echo VLC starts with its interface and the clips as the playlist. Look at Local Network in the playlist, try a
echo network stream if you have one. Fingerprint: play 04, open Tools, Media Information, press Fingerprint
echo (needs internet). Then close VLC.
echo Results: %CD%\%OUT%
echo.
rem settings stay in this kit's folder (--ignore-config: nothing from your profile, nothing saved there)
start "" /wait bin\vlc.exe --ignore-config --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\vlc-ui.txt" "%CD%\clips"
>>"%LOG%" echo vlc exit code %errorlevel%
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Please send me the results-auto and results-ui folders, and tell me what worked and what did not.
pause
exit /b 0
