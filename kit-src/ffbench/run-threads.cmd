@echo off
rem FFmpeg threading test for the tablets (vlc rt). One script, nothing to choose.
rem The new ffmpeg (pgo build) decodes every file in clips\ (video only, to nothing) with all threads, three times
rem each, in two threading modes:
rem   frame  frames are decoded in parallel (FFmpeg's default; frames wait for the frames they predict from)
rem   slice  each frame is split: VP9 tile columns, HEVC wavefront (WPP) rows, H.264 slices, when the file has them
rem each with the loop filter on, and skipped except on keyframes (nokey).
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
if not exist "bin-pgo\ffmpeg.exe" (echo bin-pgo\ffmpeg.exe is missing. Unpack the whole kit first.& pause & exit /b 1)
if not exist "bin\kitrun.exe" (echo bin\kitrun.exe is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results" set "OUT=results"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-%%i" set "OUT=results-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\threads.log"
> "%LOG%" echo FFmpeg threading test, kit %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
bin-pgo\ffmpeg.exe -hide_banner -version 2>&1 | find "ffmpeg version" >> "%LOG%"
echo.
echo FFmpeg threading test. About 10 minutes on a Surface 2, longer on a Surface RT.
echo Keep the tablet on its charger and leave it alone while it runs.
echo Results: %CD%\%OUT%
echo.
for %%f in ("clips\*") do if /i not "%%~nxf"=="README.txt" call :clip "%%f"
>>"%LOG%" echo end %date% %time%
echo.
echo Done. Zip the results folder and send it back:
echo   %CD%\%OUT%
pause
exit /b 0

:clip
echo [%time%] %~nx1
for %%t in (frame slice) do (
  for %%l in (default nokey) do (
    call :run "%~1" %%t %%l
    call :run "%~1" %%t %%l
    call :run "%~1" %%t %%l
  )
)
goto :eof

rem :run <file> <thread type> <loop filter: default|nokey>
:run
set "LF="
if not "%3"=="default" set "LF=-skip_loop_filter %3"
>>"%LOG%" echo ### %~nx1 build=pgo threads=auto tt=%2 lf=%3
bin\kitrun.exe 900 bin-pgo\ffmpeg.exe -hide_banner -nostdin -benchmark -threads 0 -thread_type %2 %LF% -stream_loop -1 -t 15 -i "%~1" -map 0:v:0 -f null - >>"%LOG%" 2>&1
goto :eof
