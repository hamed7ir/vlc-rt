@echo off
rem vlc rt pgo kit, part 1 (automatic, about 40 minutes): the counting vlc plays the clips, the media and FFmpeg's
rem test samples (lists\*.m3u) with video and sound, shows the subtitle samples over a clip, encodes with the
rem encoders, plays an https stream, runs lua, filters, visualizations and the binaural renderer. every vlc process
rem adds its counts to the results folder when it ends (vlc-<module id>.profraw: one file for vlc.exe, one for
rem libvlc.dll; the counting runtime merges each process into them). a process that crashes or hangs adds nothing;
rem the next one goes on.
rem (no parenthesized blocks around paths: a folder like "New folder (2)" would end them early)
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
rem without PWD, vlc can open its own console window and wait (vlc's Cygwin check)
set "PWD=%CD%"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\kitrun.exe lists\main-01.m3u lists\fate-01.m3u clips\01_h264-aac_mp4.mp4) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-pgo" set "OUT=results-pgo"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-pgo-%%i" set "OUT=results-pgo-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "R=%CD%\%OUT%"
set "W=%CD%\work"
if not exist "%W%" mkdir "%W%"
set "LOG=%R%\pgo.log"
rem the counting runtime's output name: %m = an id of the module (vlc.exe or libvlc.dll); it also makes the
rem runtime merge every process into that one file (like the FFmpeg kits)
set "LLVM_PROFILE_FILE=%R%\vlc-%%m.profraw"
rem --no-media-library: otherwise every vlc here saves its media library list into %APPDATA%\vlc at exit
set "V=bin\vlc.exe -I dummy --dummy-quiet --play-and-exit --no-video-title-show --ignore-config --no-media-library --verbose=0 --log-verbose=1 --file-logging"
rem KIT_DRYRUN=1: server dry run without a window or sound
if defined KIT_DRYRUN set "V=bin\vlc.exe -I dummy --dummy-quiet --play-and-exit -V dummy -A dummy --no-video-title-show --ignore-config --no-media-library --verbose=0 --log-verbose=1 --file-logging"
rem KIT_SERVER=1: the x64 training on the build server: real video windows (direct3d 11 on warp), the sound into
rem nowhere (the server has no sound device; afile still runs the whole audio chain)
if defined KIT_SERVER set "V=bin\vlc.exe -I dummy --dummy-quiet --play-and-exit -A afile --audiofile-file=NUL --no-video-title-show --ignore-config --no-media-library --verbose=0 --log-verbose=1 --file-logging"
set "C1=clips\01_h264-aac_mp4.mp4"
> "%LOG%" echo vlc rt pgo kit, part 1, %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
echo.
echo vlc rt pgo kit, part 1: about 40 minutes of clips playing with sound. Please leave the tablet alone until
echo it says Done (on the charger, screen on).
echo Results: %R%
echo.

echo clips and media
for %%L in (lists\main-*.m3u) do call :run 600 %%~nL "%%L" --run-time=8
echo FFmpeg test samples
for %%L in (lists\fate-*.m3u) do call :run 400 %%~nL "%%L" --run-time=2

echo subtitles
rem every subtitle sample of the FFmpeg set over clip 01 (text renderer, libass for .ass/.ssa, vobsub for .idx)
for %%S in (media\subs.srt fate\sub\*.srt fate\sub\*.ass fate\sub\*.ssa fate\sub\*.vtt fate\sub\*.sub fate\sub\*.idx fate\sub\*.smi fate\sub\*.rt fate\sub\*.jss fate\sub\*.lrc fate\sub\*.stl fate\sub\*.scc) do call :run 60 sub-%%~nxS "%C1%" --run-time=6 "--sub-file=%CD%\%%S"

echo encoders
call :run 300 enc-x264 "%C1%" --stop-time=5 "--sout=#transcode{vcodec=h264,venc=x264{preset=veryfast},vb=800,acodec=mp4a,ab=128,channels=2}:std{access=file,mux=mp4,dst='%W%\x264.mp4'}"
call :run 300 enc-x265 "%C1%" --stop-time=3 "--sout=#transcode{vcodec=hevc,vb=600,width=640,height=352,acodec=mp4a,ab=96,channels=2}:std{access=file,mux=mp4,dst='%W%\x265.mp4'}"
call :run 300 enc-vpx "%C1%" --stop-time=4 "--sout=#transcode{vcodec=VP80,vb=800,width=640,height=352,acodec=vorb,ab=128,channels=2}:std{access=file,mux=webm,dst='%W%\vp8.webm'}"
call :run 300 enc-theora "%C1%" --stop-time=4 "--sout=#transcode{vcodec=theo,vb=800,width=640,height=352,acodec=vorb,ab=128,channels=2}:std{access=file,mux=ogg,dst='%W%\theora.ogg'}"
call :run 300 enc-mpeg2 "%C1%" --stop-time=4 "--sout=#transcode{vcodec=mp2v,vb=2000,acodec=mpga,ab=192,channels=2}:std{access=file,mux=ts,dst='%W%\mpeg2.ts'}"
call :run 300 enc-audio-flac clips\04_mp3_chromaprint.mp3 --stop-time=8 "--sout=#transcode{acodec=flac}:std{access=file,mux=ogg,dst='%W%\a.flac.ogg'}"
call :run 300 enc-audio-opus clips\04_mp3_chromaprint.mp3 --stop-time=8 "--sout=#transcode{acodec=opus,ab=96}:std{access=file,mux=ogg,dst='%W%\a.opus'}"
rem mp3: lame inside ffmpeg, like the official build (12-03; the arm32 kit ran before lame was in)
call :run 300 enc-audio-mp3 clips\04_mp3_chromaprint.mp3 --stop-time=8 "--sout=#transcode{acodec=mp3,ab=128}:std{access=file,mux=raw,dst='%W%\a.mp3'}"
call :run 300 enc-audio-speex clips\04_mp3_chromaprint.mp3 --stop-time=8 "--sout=#transcode{acodec=spx,ab=32,channels=1,samplerate=16000}:std{access=file,mux=ogg,dst='%W%\a.spx'}"
call :run 300 enc-audio-ac3 clips\03_ac3-51_spatialaudio-headphones.ac3 --stop-time=8 "--sout=#transcode{acodec=a52,ab=192,channels=2}:std{access=file,mux=raw,dst='%W%\a.ac3'}"

echo filters and visualizations
call :run 120 vfilter-deinterlace "%C1%" --run-time=8 --deinterlace=1 --deinterlace-mode=yadif
call :run 120 vfilter-adjust "%C1%" --run-time=8 --video-filter=adjust:sharpen --contrast=1.2 --saturation=1.3
call :run 120 afilter-eq clips\04_mp3_chromaprint.mp3 --run-time=8 --audio-filter=equalizer:compressor:normvol --equalizer-preset=rock
call :run 120 visual-goom clips\04_mp3_chromaprint.mp3 --run-time=8 --audio-visual=goom
call :run 120 visual-spectrum clips\04_mp3_chromaprint.mp3 --run-time=8 --audio-visual=visual "--effect-list=spectrum,scope"
call :run 120 binaural clips\03_ac3-51_spatialaudio-headphones.ac3 --run-time=8 --stereo-mode=6
call :run 120 speed-1.5 "%C1%" --run-time=8 --rate=1.5

echo lua and network
call :run 120 lua-dumpmeta clips\04_mp3_chromaprint.mp3 -I luaintf --lua-intf dumpmeta
call :run 120 https "https://streams.videolan.org/samples/MPEG-4/test_qcif_200_aac_64.mp4" --run-time=20

>>"%LOG%" echo.
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Now run-pgo-ui.cmd (the interface tour), then send me both results folders.
pause
exit /b 0

:run
rem %1 time limit (s), %2 run name, %3 input, %4.. extra vlc options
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
