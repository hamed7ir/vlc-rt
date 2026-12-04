@echo off
rem FFmpeg 9.0.2 PGO training run (vlc rt / kodi rt / ffmpeg-rt). One script, nothing to choose.
rem An INSTRUMENTED ffmpeg.exe (it counts which code runs) works through the command lists in tests\:
rem every encoder, every file they write, the clips in media\, FFmpeg's own samples in fate\, hardware decoding,
rem pixel and sample format conversions, filters, remuxing. Your own files in extra\ are decoded too.
rem The counts go to results\prof\*.profraw. Send the whole results folder back.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
if not exist "bin\ffmpeg.exe" (echo bin\ffmpeg.exe is missing. Unpack the whole kit first.& pause & exit /b 1)
if not exist "bin\kitrun.exe" (echo bin\kitrun.exe is missing. Unpack the whole kit first.& pause & exit /b 1)

set "OUT="
if not exist "results" set "OUT=results"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-%%i" set "OUT=results-%%i"
if not defined OUT (echo No free name for a results folder: move the old results folders away first.& pause & exit /b 1)
mkdir "%OUT%\prof" || (echo Cannot make %OUT%\prof & pause & exit /b 1)
if not exist "work\enc" mkdir "work\enc"
if not exist "work\tmp" mkdir "work\tmp"
if not exist "work\remux" mkdir "work\remux"

rem %%m: the profile runtime merges every run of the same exe into one file
set "LLVM_PROFILE_FILE=%CD%\%OUT%\prof\ffmpeg-%%m.profraw"
set "LOG=%CD%\%OUT%\log.txt"
set "OKS=%CD%\%OUT%\ok.txt"
set "FAILS=%CD%\%OUT%\failed.txt"
set "TIMES=%CD%\%OUT%\phases.txt"
type nul > "%OKS%"
type nul > "%FAILS%"

set "TOTAL=0"
for %%L in (encode decode hw swscale swresample filters remux) do (
  for /f %%n in ('find /c "~" ^< "tests\%%L.txt"') do call :addtotal %%n
)
set "DONE=0"

> "%LOG%" echo FFmpeg PGO training run, kit %~dp0
>>"%LOG%" echo start %date% %time%
ver >> "%LOG%"
>>"%LOG%" echo CPU: %PROCESSOR_IDENTIFIER%, %NUMBER_OF_PROCESSORS% cores
bin\ffmpeg.exe -hide_banner -version >> "%LOG%" 2>&1
> "%TIMES%" echo start %date% %time%

echo.
echo FFmpeg PGO training run: %TOTAL% commands, plus your files in extra\.
echo This takes a long time (an hour or more on a Surface 2, longer on a Surface RT).
echo Keep the tablet on its charger. The screen stays on while it runs.
echo Results: %CD%\%OUT%
echo.

for %%L in (encode decode hw swscale swresample filters remux) do call :runlist %%L

rem your own files: decoded as the clips in media\ are, and through the hardware decoders
>>"%TIMES%" echo extra %date% %time%
for %%f in ("extra\*") do if /i not "%%~nxf"=="README.txt" call :extra "%%f"

>>"%TIMES%" echo end %date% %time%
>>"%LOG%" echo end %date% %time%
set "NOK=0"
set "NFAIL=0"
for /f %%n in ('find /c /v "" ^< "%OKS%"') do set "NOK=%%n"
for /f %%n in ('find /c /v "" ^< "%FAILS%"') do set "NFAIL=%%n"
dir "%OUT%\prof" >> "%LOG%"
echo.
echo Done: %NOK% commands ok, %NFAIL% failed (failures are fine, they are listed in failed.txt).
echo Zip this folder and send it back:
echo   %CD%\%OUT%
echo The work folder (test files) can be deleted afterwards.
pause
exit /b 0

:addtotal
set /a TOTAL+=%1
goto :eof

:runlist
>>"%TIMES%" echo %1 %date% %time%
echo [%time%] %1
for /f "usebackq eol=# tokens=1,2,* delims=~" %%a in ("tests\%1.txt") do (
  call :progress %1 "%%a"
  >>"%LOG%" echo ### %%a
  bin\kitrun.exe %%b bin\ffmpeg.exe -hide_banner -nostdin -y -loglevel error %%c >>"%LOG%" 2>&1
  if errorlevel 1 (>>"%FAILS%" echo %1 %%a) else (if errorlevel 0 (>>"%OKS%" echo %%a) else (>>"%FAILS%" echo %1 %%a))
)
goto :eof

:progress
set /a DONE+=1
title FFmpeg PGO %DONE%/%TOTAL% %~1
set /a MOD=DONE %% 25
if "%MOD%"=="0" echo [%time%] %DONE% of %TOTAL%  (%~1: %~2)
goto :eof

:extra
set "EF=%~1"
set "EN=%~nx1"
set "C=-hide_banner -nostdin -y -loglevel error"
echo [%time%] extra: %EN%
>>"%LOG%" echo ### extra %EN%
bin\kitrun.exe 900 bin\ffmpeg.exe %C% -stream_loop -1 -t 60 -i "%EF%" -f null - >>"%LOG%" 2>&1
call :rc "extra-dec %EN%"
bin\kitrun.exe 900 bin\ffmpeg.exe %C% -threads 1 -stream_loop -1 -t 30 -i "%EF%" -f null - >>"%LOG%" 2>&1
call :rc "extra-dec1t %EN%"
bin\kitrun.exe 900 bin\ffmpeg.exe %C% -stream_loop -1 -t 30 -i "%EF%" -map 0:v:0? -pix_fmt bgra -f null - >>"%LOG%" 2>&1
call :rc "extra-decbgra %EN%"
bin\kitrun.exe 900 bin\ffmpeg.exe %C% -stream_loop -1 -t 30 -i "%EF%" -map 0:a:0? -af aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo -f null - >>"%LOG%" 2>&1
call :rc "extra-decs16 %EN%"
bin\kitrun.exe 900 bin\ffmpeg.exe %C% -hwaccel d3d11va -hwaccel_output_format d3d11 -t 60 -i "%EF%" -map 0:v:0? -f null - >>"%LOG%" 2>&1
call :rc "extra-hwd3d11 %EN%"
bin\kitrun.exe 900 bin\ffmpeg.exe %C% -hwaccel d3d11va -t 60 -i "%EF%" -map 0:v:0? -f null - >>"%LOG%" 2>&1
call :rc "extra-hwd3d11copy %EN%"
bin\kitrun.exe 900 bin\ffmpeg.exe %C% -hwaccel dxva2 -hwaccel_output_format dxva2_vld -t 60 -i "%EF%" -map 0:v:0? -f null - >>"%LOG%" 2>&1
call :rc "extra-hwdxva2 %EN%"
goto :eof

:rc
if errorlevel 1 (>>"%FAILS%" echo %~1) else (if errorlevel 0 (>>"%OKS%" echo %~1) else (>>"%FAILS%" echo %~1))
goto :eof
