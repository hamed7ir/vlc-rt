@echo off
rem vlc rt kit 5, part 1 (automatic, about 10 minutes): the rest of the official libraries. Plays each clip in
rem clips\ once (01 h.264 + aac in mp4, 02 vp9 through libvpx, 03 5.1 to headphones through spatialaudio, 04 an
rem mp3; the chromaprint fingerprint is in run-ui), then the encoders (x264, x265: short transcodes of 01, played back), then an https
rem stream (gnutls; needs internet, it just fails without), then the module list.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
rem without PWD, vlc --version/--list open their own console window and wait for RETURN (vlc's Cygwin check)
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe bin\hrtfs\dodeca_and_7channel_3DSL_HRTF.sofa) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-auto" set "OUT=results-auto"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-auto-%%i" set "OUT=results-auto-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "R=%CD%\%OUT%"
set "LOG=%R%\kit5-auto.log"
set "V=bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --no-video-title-show --ignore-config --verbose=0 --log-verbose=2 --file-logging"
> "%LOG%" echo vlc rt kit 5 auto, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt kit 5, part 1. Watch and listen; 03 should sound "around your head" on headphones.
echo Results: %R%
echo.
>>"%LOG%" echo.
>>"%LOG%" echo == version
bin\kitrun.exe 60 bin\vlc.exe --version > "%R%\version.txt" 2>&1
type "%R%\version.txt" | find "kitrun:" >> "%LOG%"
>>"%LOG%" echo == module list
bin\kitrun.exe 120 bin\vlc.exe --list > "%R%\modules.txt" 2>&1
type "%R%\modules.txt" | find "kitrun:" >> "%LOG%"

call :run 240 01-aac "clips\01_h264-aac_mp4.mp4"
call :run 240 02-vpx "clips\02_vp9-opus_mkv-vpx.mkv" --codec=vpx
rem stereo mode 6 = headphones: the binauralizer (vlc picks it itself when windows reports headphones)
call :run 240 03-spatialaudio "clips\03_ac3-51_spatialaudio-headphones.ac3" --stereo-mode=6
call :run 120 04-mp3 "clips\04_mp3_chromaprint.mp3"

echo encoders: x264 (5 s), x265 (2 s), then both played back
call :run 600 05-x264-encode "clips\01_h264-aac_mp4.mp4" --stop-time=5 "--sout=#transcode{vcodec=h264,venc=x264{preset=ultrafast},vb=400,width=320,height=176,acodec=mp4a,ab=96,channels=2}:std{access=file,mux=mp4,dst='%R%\x264.mp4'}"
call :run 900 06-x265-encode "clips\01_h264-aac_mp4.mp4" --stop-time=2 "--sout=#transcode{vcodec=hevc,vb=300,width=320,height=176,acodec=mp4a,ab=96,channels=2}:std{access=file,mux=mp4,dst='%R%\x265.mp4'}"
rem (no parenthesized blocks around paths: a folder like "New folder (2)" would end them early)
if exist "%R%\x264.mp4" call :run 120 07-x264-play "%R%\x264.mp4"
if not exist "%R%\x264.mp4" >>"%LOG%" echo x264.mp4 was not written
if exist "%R%\x265.mp4" call :run 120 08-x265-play "%R%\x265.mp4"
if not exist "%R%\x265.mp4" >>"%LOG%" echo x265.mp4 was not written

echo https (gnutls): a 1 MB sample from streams.videolan.org (needs internet)
call :run 120 09-https "https://streams.videolan.org/samples/MPEG-4/test_qcif_200_aac_64.mp4"

>>"%LOG%" echo.
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Now run-ui.cmd, then send me both results folders.
pause
exit /b 0

:run
rem %1 time limit (s), %2 log name, %3 input, %4.. extra vlc options
set "T=%~1"
set "N=%~2"
set "F=%~3"
shift & shift & shift
set "X="
:args
if "%~1"=="" goto go
set X=%X% %1
shift
goto args
:go
echo %N%
>>"%LOG%" echo.
>>"%LOG%" echo == %N%
bin\kitrun.exe %T% %V% "--logfile=%R%\%N%.txt" %X% "%F%" >> "%LOG%" 2>&1
exit /b 0
