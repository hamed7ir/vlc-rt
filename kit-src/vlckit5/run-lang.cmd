@echo off
rem vlc rt kit 5, part 3 (one minute): the translations. VLC starts in German (--language de, which vlc.exe turns into LANG=de); look at the menus
rem (Medien, Wiedergabe, Audio, Video, Untertitel, Werkzeuge, Ansicht, Hilfe), then close it. Without this option
rem VLC follows the Windows display language.
setlocal EnableExtensions DisableDelayedExpansion
set "PATH=%SystemRoot%\System32;%SystemRoot%;%SystemRoot%\System32\Wbem"
cd /d "%~dp0"
for %%f in (bin\vlc.exe bin\libvlc.dll bin\locale\de\LC_MESSAGES\vlc.mo) do if not exist "%%f" (echo %%f is missing. Unpack the whole kit first.& pause & exit /b 1)
set "OUT="
if not exist "results-lang" set "OUT=results-lang"
for /l %%i in (2,1,99) do if not defined OUT if not exist "results-lang-%%i" set "OUT=results-lang-%%i"
if not defined OUT (echo No free name for a results folder: move the old ones away first.& pause & exit /b 1)
mkdir "%OUT%" || (echo Cannot make %OUT% & pause & exit /b 1)
echo.
echo VLC starts in German. Look at the menus, then close it.
echo.
start "" /wait bin\vlc.exe --language de --ignore-config --log-verbose=2 --file-logging "--logfile=%CD%\%OUT%\vlc-lang.txt"
echo Done.
pause
exit /b 0
