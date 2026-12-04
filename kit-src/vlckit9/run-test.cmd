@echo off
rem vlc rt kit 9b (about 15 minutes): the final build (whole vlc with pgo + thinlto, the profile from the pgo kit,
rem and lame for mp3 encoding) against kit 8, taking turns, so heat and background work hit both the same:
rem 1. playback: hevc 10-bit 1080p, h.264 1080p decoded in software, vp9 480p60, an mp3 (cpu time, late pictures)
rem 2. mp3 encoding: 15 s of the mp3 converted to a 128 kb/s mp3 (kit 8 has no mp3 encoder, the new build has)
rem 3. start-up: vlc without a window, and vlc with its qt interface (time until it has played a short clip)
rem 4. decode speed: old and new ffmpeg.exe decode the same clips as fast as they can
rem (no parenthesized blocks around paths: a folder like "New folder (2)" would end them early)
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe bin\ffmpeg.exe bin-old\vlc.exe bin-old\libvlc.dll bin-old\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4 clips\h264-high_1080p_aac_sintel.mp4 clips\vp9_480p60_opus_bbb.mkv clips\mp3_320k_gymnopedie2.mp3) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-kit9b" set "OUT=results-kit9b"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-kit9b-%%i" set "OUT=results-kit9b-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "R=%CD%\%OUT%"
set "LOG=%R%\kit9.log"
set "FS=--fullscreen"
set "ST=40"
set "SV=30"
set "SA=15"
set "QT="
rem KIT_DRYRUN=1: server dry run without a window or sound
if defined KIT_DRYRUN set "FS=-V dummy -A dummy"
if defined KIT_DRYRUN set "ST=4"
if defined KIT_DRYRUN set "SV=4"
if defined KIT_DRYRUN set "SA=4"
if defined KIT_DRYRUN set "QT=-I dummy -V dummy -A dummy"
> "%LOG%" echo vlc rt kit 9b, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt kit 9b: clips play full screen (old and new vlc taking turns), an mp3 is encoded, vlc opens and
echo closes a few times, then FFmpeg decodes in a black window. Please do not touch the tablet until it says Done.
echo Results: %R%
echo.

call :play hevc10-1080 old-1 bin-old %ST% clips\hevc-main10_1080p_aac_sintel.mp4
call :play hevc10-1080 new-1 bin %ST% clips\hevc-main10_1080p_aac_sintel.mp4
call :play hevc10-1080 old-2 bin-old %ST% clips\hevc-main10_1080p_aac_sintel.mp4
call :play hevc10-1080 new-2 bin %ST% clips\hevc-main10_1080p_aac_sintel.mp4
call :play h264sw-1080 old-1 bin-old %ST% clips\h264-high_1080p_aac_sintel.mp4 "--avcodec-hw=none"
call :play h264sw-1080 new-1 bin %ST% clips\h264-high_1080p_aac_sintel.mp4 "--avcodec-hw=none"
call :play h264sw-1080 old-2 bin-old %ST% clips\h264-high_1080p_aac_sintel.mp4 "--avcodec-hw=none"
call :play h264sw-1080 new-2 bin %ST% clips\h264-high_1080p_aac_sintel.mp4 "--avcodec-hw=none"
call :play vp9-480p60 old-1 bin-old %SV% clips\vp9_480p60_opus_bbb.mkv
call :play vp9-480p60 new-1 bin %SV% clips\vp9_480p60_opus_bbb.mkv
call :play vp9-480p60 old-2 bin-old %SV% clips\vp9_480p60_opus_bbb.mkv
call :play vp9-480p60 new-2 bin %SV% clips\vp9_480p60_opus_bbb.mkv
call :play mp3 old-1 bin-old %SA% clips\mp3_320k_gymnopedie2.mp3
call :play mp3 new-1 bin %SA% clips\mp3_320k_gymnopedie2.mp3
call :play mp3 old-2 bin-old %SA% clips\mp3_320k_gymnopedie2.mp3
call :play mp3 new-2 bin %SA% clips\mp3_320k_gymnopedie2.mp3

rem mp3 encoding (lame inside ffmpeg, like official vlc): kit 8 should say it has no mp3 encoder
call :enc mp3 old-1 bin-old
call :enc mp3 new-1 bin

rem start-up, old and new taking turns: no window (5 times each), then the qt interface (3 times each)
for %%i in (1 2 3 4 5) do call :startpair dummy %%i -I dummy --dummy-quiet -V dummy -A dummy
for %%i in (1 2 3) do call :startpair qt %%i --no-qt-privacy-ask %QT%

call :dec hevc10-1080 old-1 bin-old\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec hevc10-1080 new-1 bin\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec h264-1080 old-1 bin-old\ffmpeg.exe clips\h264-high_1080p_aac_sintel.mp4
call :dec h264-1080 new-1 bin\ffmpeg.exe clips\h264-high_1080p_aac_sintel.mp4
call :dec vp9-480p60 old-1 bin-old\ffmpeg.exe clips\vp9_480p60_opus_bbb.mkv
call :dec vp9-480p60 new-1 bin\ffmpeg.exe clips\vp9_480p60_opus_bbb.mkv
call :dec hevc10-1080 old-2 bin-old\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec hevc10-1080 new-2 bin\ffmpeg.exe clips\hevc-main10_1080p_aac_sintel.mp4
call :dec h264-1080 old-2 bin-old\ffmpeg.exe clips\h264-high_1080p_aac_sintel.mp4
call :dec h264-1080 new-2 bin\ffmpeg.exe clips\h264-high_1080p_aac_sintel.mp4
call :dec vp9-480p60 old-2 bin-old\ffmpeg.exe clips\vp9_480p60_opus_bbb.mkv
call :dec vp9-480p60 new-2 bin\ffmpeg.exe clips\vp9_480p60_opus_bbb.mkv

>>"%LOG%" echo.
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Send me the %OUT% folder.
pause
exit /b 0

:play
rem %1 test, %2 run, %3 bin folder, %4 seconds, %5 clip, %6 extra option: vlc's log counts the late pictures
echo play %~1 %~2
>>"%LOG%" echo.
>>"%LOG%" echo == play-%~1-%~2
bin\kitrun.exe 180 %3\vlc.exe -I dummy --dummy-quiet --play-and-exit %FS% --no-video-title-show --ignore-config --no-media-library --verbose=0 --log-verbose=2 --file-logging --stop-time=%4 "--logfile=%R%\play-%~1-%~2.txt" %6 "%~5" >> "%LOG%" 2>&1
exit /b 0

:startpair
rem %1 test, %2 round, %3.. interface options: the old vlc, then the new one
set "T=%~1"
set "I=%~2"
shift & shift
set "Y="
:pargs
if "%~1"=="" goto pgo
set Y=%Y% %1
shift
goto pargs
:pgo
call :startup %T% old-%I% bin-old %Y%
call :startup %T% new-%I% bin %Y%
exit /b 0

:startup
rem %1 test, %2 run, %3 bin folder, %4.. interface options: vlc opens, plays 2 s of the mp3, closes
echo start %~1 %~2
set "B=%~3"
set "N=start-%~1-%~2"
shift & shift & shift
set "X="
:sargs
if "%~1"=="" goto sgo
set X=%X% %1
shift
goto sargs
:sgo
>>"%LOG%" echo.
>>"%LOG%" echo == %N%
bin\kitrun.exe 120 %B%\vlc.exe %X% --play-and-exit --ignore-config --no-media-library --verbose=0 --run-time=2 clips\mp3_320k_gymnopedie2.mp3 >> "%LOG%" 2>&1
exit /b 0

:enc
rem %1 test, %2 run, %3 bin folder: 15 s of the mp3 re-encoded to a 128 kb/s mp3 in the results folder
echo encode %~1 %~2
>>"%LOG%" echo.
>>"%LOG%" echo == enc-%~1-%~2
bin\kitrun.exe 180 %3\vlc.exe -I dummy --dummy-quiet --play-and-exit --ignore-config --no-media-library --verbose=0 --log-verbose=2 --file-logging "--logfile=%R%\enc-%~1-%~2.txt" --stop-time=15 "--sout=#transcode{acodec=mp3,ab=128,channels=2}:std{access=file,mux=raw,dst='%R%\enc-%~1-%~2.mp3'}" clips\mp3_320k_gymnopedie2.mp3 >> "%LOG%" 2>&1
exit /b 0

:dec
rem %1 test, %2 run, %3 ffmpeg.exe, %4 clip: decode only (video and audio), as fast as possible
echo decode %~1 %~2
>>"%LOG%" echo.
>>"%LOG%" echo == dec-%~1-%~2
bin\kitrun.exe 300 %3 -hide_banner -nostdin -benchmark -i "%~4" -f null - > "%R%\dec-%~1-%~2.txt" 2>&1
type "%R%\dec-%~1-%~2.txt" | find "kitrun:" >> "%LOG%"
exit /b 0
