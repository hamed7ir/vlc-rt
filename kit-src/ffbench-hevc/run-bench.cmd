@echo off
rem FFmpeg HEVC decoding benchmark for the tablets (vlc rt). One script, nothing to choose.
rem Three ffmpeg builds decode every file in clips\ (video only, to nothing); the fastest try counts:
rem   pgo      FFmpeg 9.0.2 PGO with the 11-30 profile plus this week's HEVC run (12-01)
rem   pgo1130  the same source with the 11-30 profile only (HEVC barely in it)
rem   plain    the same source without a profile
rem All threads (3 tries) and one thread (2 tries). For 10-bit files also decode + 10-bit to 8-bit, like VLC.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
for %%b in (pgo pgo1130 plain) do if not exist "bin-%%b\ffmpeg.exe" (echo bin-%%b\ffmpeg.exe is missing. Unpack the whole kit first.& pause & exit /b 1)
if not exist "bin\kitrun.exe" (echo bin\kitrun.exe is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results" set "OUT=results"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-%%i" set "OUT=results-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
set "LOG=%CD%\%OUT%\bench.log"
> "%LOG%" echo FFmpeg HEVC decoding benchmark, kit %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
for %%b in (pgo pgo1130 plain) do bin-%%b\ffmpeg.exe -hide_banner -version 2>&1 | find "ffmpeg version" >> "%LOG%"
echo.
echo FFmpeg HEVC decoding benchmark. It takes about 15 minutes on a Surface 2, longer on a Surface RT.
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
for %%b in (pgo pgo1130 plain) do (
  call :run "%~1" %%b auto 15 decode
  call :run "%~1" %%b auto 15 decode
  call :run "%~1" %%b auto 15 decode
  call :run "%~1" %%b 1 8 decode
  call :run "%~1" %%b 1 8 decode
)
echo %~n1| findstr /i "main10 10bit 10-bit" >nul && (
  for %%b in (pgo plain) do (
    call :run "%~1" %%b auto 15 to8bit
    call :run "%~1" %%b auto 15 to8bit
  )
)
goto :eof

rem :run <file> <build> <threads auto|1> <seconds of content> <decode|to8bit>
:run
set "TH=%3"
if "%TH%"=="auto" set "TH=0"
set "VF="
if "%5"=="to8bit" set "VF=-vf format=yuv420p"
>>"%LOG%" echo ### %~nx1 build=%2 threads=%3 mode=%5
bin\kitrun.exe 900 bin-%2\ffmpeg.exe -hide_banner -nostdin -benchmark -threads %TH% -stream_loop -1 -t %4 -i "%~1" -map 0:v:0 %VF% -f null - >>"%LOG%" 2>&1
goto :eof
