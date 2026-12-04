# vlc-rt: update the own MSYS2 (F:\vlc-rt\tools\msys64) and install the build tools Hamed approved
# (PLAN.md section 7: autoconf, automake, libtool, m4, pkgconf, make, patch, perl, gperf, bison, flex).
# The shared D:\MSYS2 is not touched. Log: F:\vlc-rt\logs\msys2-setup.log
$ErrorActionPreference = 'Continue'
$env:MSYS2_PATH_TYPE = 'minimal'; $env:CHERE_INVOKING = '1'; $env:MSYSTEM = 'MSYS'
$b = 'F:\vlc-rt\tools\msys64\usr\bin\bash.exe'
$log = 'F:\vlc-rt\logs\msys2-setup.log'
"start $(Get-Date -Format s)" | Out-File -Encoding utf8 $log
foreach ($round in 1, 2) {
    "=== pacman -Syu round $round" | Out-File -Encoding utf8 -Append $log
    & $b -lc 'pacman -Syu --noconfirm 2>&1' 2>&1 | Out-File -Encoding utf8 -Append $log
}
"=== tools" | Out-File -Encoding utf8 -Append $log
& $b -lc 'pacman -S --needed --noconfirm autoconf automake libtool m4 pkgconf make patch perl gperf bison flex 2>&1' 2>&1 |
    Out-File -Encoding utf8 -Append $log
& $b -lc 'for t in autoconf automake libtoolize m4 pkg-config make patch perl gperf bison flex; do printf "%-12s " $t; $t --version 2>/dev/null | head -1; done' 2>&1 |
    Out-File -Encoding utf8 -Append $log
"end $(Get-Date -Format s)" | Out-File -Encoding utf8 -Append $log
