@echo off
rem vlc rt kit 6 (about 8 minutes): the NEON 10-bit converter on the tablet.
rem 1. test_fast10.exe: the NEON converter against swscale and plain C, every byte, then ms per 1080p frame.
rem 2. the two 10-bit sintel clips, 40 s each, full screen with sound, four runs each, taking turns: old
rem    (swscale's C code, --no-swscale-fast10) and new (the NEON fast path). vlc's log counts the late
rem    pictures, kitrun the cpu time.
rem (no parenthesized blocks around paths: a folder like "New folder (2)" would end them early)
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
rem without PWD, vlc can open its own console window and wait (vlc's Cygwin check)
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe bin\test_fast10.exe clips\hevc-main10_1080p_aac_sintel.mp4 clips\hevc-main10_720p_aac_sintel.mp4) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-bench" set "OUT=results-bench"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-bench-%%i" set "OUT=results-bench-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "R=%CD%\%OUT%"
set "LOG=%R%\kit6-bench.log"
set "V=bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --fullscreen --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging --stop-time=40"
rem KIT_DRYRUN=1: server dry run without a window or sound
if defined KIT_DRYRUN set "V=bin\vlc.exe -I dummy --dummy-quiet --play-and-exit -V dummy -A dummy --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging --stop-time=4"
> "%LOG%" echo vlc rt kit 6 bench, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt kit 6: first the converter test (about a minute), then the two clips play full screen, four times
echo each. Please do not touch the tablet until it says Done.
echo Results: %R%
echo.
echo converter test
>>"%LOG%" echo.
>>"%LOG%" echo == test_fast10
bin\kitrun.exe 600 bin\test_fast10.exe 60 > "%R%\test_fast10.txt" 2>&1
type "%R%\test_fast10.txt" >> "%LOG%"

call :play 1080-old-1 clips\hevc-main10_1080p_aac_sintel.mp4 --no-swscale-fast10
call :play 1080-new-1 clips\hevc-main10_1080p_aac_sintel.mp4
call :play 720-old-1 clips\hevc-main10_720p_aac_sintel.mp4 --no-swscale-fast10
call :play 720-new-1 clips\hevc-main10_720p_aac_sintel.mp4
call :play 1080-old-2 clips\hevc-main10_1080p_aac_sintel.mp4 --no-swscale-fast10
call :play 1080-new-2 clips\hevc-main10_1080p_aac_sintel.mp4
call :play 720-old-2 clips\hevc-main10_720p_aac_sintel.mp4 --no-swscale-fast10
call :play 720-new-2 clips\hevc-main10_720p_aac_sintel.mp4

>>"%LOG%" echo.
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Send me the %OUT% folder.
pause
exit /b 0

:play
rem %1 run name, %2 clip, %3 extra vlc option (nothing for the new path)
echo %~1
>>"%LOG%" echo.
>>"%LOG%" echo == %~1
bin\kitrun.exe 120 %V% "--logfile=%R%\%~1.txt" %3 "%~2" >> "%LOG%" 2>&1
exit /b 0
