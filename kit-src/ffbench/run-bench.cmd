@echo off
rem FFmpeg decoding benchmark for the tablets (vlc rt). One script, nothing to choose.
rem Three ffmpeg builds decode every file in clips\ (video only, to nothing), three times each (the fastest counts):
rem   pgo      the new all-codec FFmpeg 9.0.2 with this week's tablet profile (PGO + ThinLTO), with the VP9 patch
rem   plain    the same source without the profile (what PGO gives = pgo vs plain)
rem   release  the published ffmpeg-rt 9.0.2 (Kodi RT's FFmpeg, older profile)
rem All threads and one thread; then pgo and plain again with the loop filter skipped (nokey, all).
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
for %%b in (pgo plain release) do if not exist "bin-%%b\ffmpeg.exe" (echo bin-%%b\ffmpeg.exe is missing. Unpack the whole kit first.& pause & exit /b 1)
if not exist "bin\kitrun.exe" (echo bin\kitrun.exe is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results" set "OUT=results"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-%%i" set "OUT=results-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\bench.log"
> "%LOG%" echo FFmpeg decoding benchmark, kit %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
for %%b in (pgo plain release) do bin-%%b\ffmpeg.exe -hide_banner -version 2>&1 | find "ffmpeg version" >> "%LOG%"
echo.
echo FFmpeg decoding benchmark. It takes about 40 minutes on a Surface 2, longer on a Surface RT.
echo Keep the tablet on its charger and leave it alone while it runs (other programs change the numbers).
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
for %%b in (pgo plain release) do (
  call :run "%~1" %%b auto 15 default
  call :run "%~1" %%b auto 15 default
  call :run "%~1" %%b auto 15 default
  call :run "%~1" %%b 1 8 default
  call :run "%~1" %%b 1 8 default
  call :run "%~1" %%b 1 8 default
)
for %%b in (pgo plain) do (
  call :run "%~1" %%b auto 15 nokey
  call :run "%~1" %%b auto 15 nokey
  call :run "%~1" %%b auto 15 all
  call :run "%~1" %%b auto 15 all
)
goto :eof

rem :run <file> <build> <threads auto|1> <seconds of content> <loop filter: default|nokey|all>
:run
set "TH=%3"
if "%TH%"=="auto" set "TH=0"
set "LF="
if not "%5"=="default" set "LF=-skip_loop_filter %5"
>>"%LOG%" echo ### %~nx1 build=%2 threads=%3 lf=%5
bin\kitrun.exe 900 bin-%2\ffmpeg.exe -hide_banner -nostdin -benchmark -threads %TH% %LF% -stream_loop -1 -t %4 -i "%~1" -map 0:v:0 -f null - >>"%LOG%" 2>&1
goto :eof
