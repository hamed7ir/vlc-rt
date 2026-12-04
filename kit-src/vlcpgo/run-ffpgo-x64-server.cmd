@echo off
rem vlc rt x64 training on the build server, part 1 (12-03): the two FFmpeg PGO kits (the arm32 kits with the x64
rem counting ffmpeg.exe), one after the other, no windows. start it pinned to 8 of the 16 cores (the server is
rem shared), the affinity goes down to every ffmpeg.exe:
rem   start /b /wait /affinity FF cmd /c run-ffpgo-x64-server.cmd
rem results: <kit>\results\prof\ffmpeg-*.profraw in each kit folder. "pause" at the end of a kit reads nul.
rem full paths: this shell has NoDefaultCurrentDirectoryInExePath, a bare "run-pgo.cmd" is not found
setlocal
set "K1=F:\vlc-rt\kit\ffmpeg-pgo-kit-x64-20261203"
set "K2=F:\vlc-rt\kit\ffmpeg-pgo-hevc-kit-x64-20261203"
cd /d "%K1%" || exit /b 1
call "%K1%\run-pgo.cmd" < nul
cd /d "%K2%" || exit /b 1
call "%K2%\run-pgo.cmd" < nul
echo ffmpeg kits done
