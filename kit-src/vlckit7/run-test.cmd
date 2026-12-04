@echo off
rem vlc rt kit 7 (about 12 minutes): NEON for 10-bit HEVC (SAO filters, weighted prediction) on the tablet.
rem 1. checkasm: FFmpeg's own test of every NEON function against its C version (the new ones and all the
rem    others), then the timings of the hevc ones.
rem 2. decode speed: old and new ffmpeg.exe decode the two 10-bit sintel clips as fast as they can, taking turns.
rem 3. playback: old vlc (kit 6) and new vlc play the 1080p clip 40 s full screen with sound, taking turns.
rem (no parenthesized blocks around paths: a folder like "New folder (2)" would end them early)
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe bin\checkasm.exe bin\ffmpeg.exe bin-old\vlc.exe bin-old\libvlc.dll bin-old\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4 clips\hevc-main10_720p_aac_sintel.mp4) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-kit7" set "OUT=results-kit7"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-kit7-%%i" set "OUT=results-kit7-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "R=%CD%\%OUT%"
set "LOG=%R%\kit7.log"
set "FS=--fullscreen"
set "ST=40"
rem KIT_DRYRUN=1: server dry run without a window or sound
if defined KIT_DRYRUN set "FS=-V dummy -A dummy"
if defined KIT_DRYRUN set "ST=4"
> "%LOG%" echo vlc rt kit 7, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt kit 7: first FFmpeg's checks (a few minutes, a black window), then decode speed, then the 1080p
echo clip plays full screen 4 times. Please do not touch the tablet until it says Done.
echo Results: %R%
echo.

echo checkasm, all functions
>>"%LOG%" echo.
>>"%LOG%" echo == checkasm all
bin\kitrun.exe 1200 bin\checkasm.exe > "%R%\checkasm-all.txt" 2>&1
type "%R%\checkasm-all.txt" | find "kitrun:" >> "%LOG%"
echo checkasm timings
>>"%LOG%" echo == checkasm bench
bin\kitrun.exe 900 bin\checkasm.exe --test=hevc_sao --bench > "%R%\checkasm-bench-sao.txt" 2>&1
bin\kitrun.exe 900 bin\checkasm.exe --test=hevc_pel --bench > "%R%\checkasm-bench-pel.txt" 2>&1

call :dec dec-1080-old-1 bin-old\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec dec-1080-new-1 bin\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec dec-720-old-1 bin-old\ffmpeg.exe clips\hevc-main10_720p_aac_sintel.mp4
call :dec dec-720-new-1 bin\ffmpeg.exe clips\hevc-main10_720p_aac_sintel.mp4
call :dec dec-1080-old-2 bin-old\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec dec-1080-new-2 bin\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec dec-720-old-2 bin-old\ffmpeg.exe clips\hevc-main10_720p_aac_sintel.mp4
call :dec dec-720-new-2 bin\ffmpeg.exe clips\hevc-main10_720p_aac_sintel.mp4

call :play play-1080-old-1 bin-old
call :play play-1080-new-1 bin
call :play play-1080-old-2 bin-old
call :play play-1080-new-2 bin

>>"%LOG%" echo.
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Send me the %OUT% folder.
pause
exit /b 0

:dec
rem %1 run name, %2 ffmpeg.exe, %3 clip: decode only (video and audio), as fast as possible
echo %~1
>>"%LOG%" echo.
>>"%LOG%" echo == %~1
bin\kitrun.exe 300 %2 -hide_banner -nostdin -benchmark -i "%~3" -f null - > "%R%\%~1.txt" 2>&1
type "%R%\%~1.txt" | find "kitrun:" >> "%LOG%"
exit /b 0

:play
rem %1 run name, %2 bin folder: the 1080p clip, ST seconds, with vlc's log for the late pictures
echo %~1
>>"%LOG%" echo.
>>"%LOG%" echo == %~1
bin\kitrun.exe 120 %2\vlc.exe -I dummy --dummy-quiet --play-and-exit %FS% --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging --stop-time=%ST% "--logfile=%R%\%~1.txt" "clips\hevc-main10_1080p_aac_sintel.mp4" >> "%LOG%" 2>&1
exit /b 0
