# vlc-rt: run one command line in the own MSYS2 bash (minimal PATH, MSYS mode). Usage: run-msys.ps1 '<bash command>'
param([string]$cmd)
$env:MSYS2_PATH_TYPE = 'minimal'; $env:CHERE_INVOKING = '1'; $env:MSYSTEM = 'MSYS'
& F:\vlc-rt\tools\msys64\usr\bin\bash.exe -lc $cmd
exit $LASTEXITCODE
