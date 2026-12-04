@echo off
rem vlc rt x64 training on the build server, part 2 (12-03): the vlc pgo kit with real video windows (direct3d 11 on
rem warp) and the sound into nowhere (KIT_SERVER=1), then the interface tour through ui automation. start it pinned
rem to 8 of the 16 cores:
rem   start /b /wait /affinity FF cmd /c run-vlcpgo-x64-server.cmd
rem results: <kit>\results-pgo\vlc-*.profraw and <kit>\results-ui\vlc-*.profraw
rem full paths: this shell has NoDefaultCurrentDirectoryInExePath, a bare "run-pgo.cmd" is not found
setlocal
set "K=F:\vlc-rt\kit\vlc-rt-pgo-x64-20261203"
set "KIT_SERVER=1"
cd /d "%K%" || exit /b 1
call "%K%\run-pgo.cmd" < nul
echo part 1 done
powershell -NoProfile -ExecutionPolicy Bypass -File F:\vlc-rt\kit-src\vlcpgo\ui-tour-server.ps1 "%K%" "%K%\results-ui"
echo interface tour done
