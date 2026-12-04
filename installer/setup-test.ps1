# VLC media player RT: Setup round trip on the build machine (adapted from Notepad++ RT's tools\setup-test.ps1):
# silent install (a colour), check files and registry, silent uninstall, check that nothing is left. Writes only
# HKCU (and HKLM verbs of our own when Explorer runs elevated, as on the build server), the test folder and the
# Start menu shortcut.
#   powershell -File setup-test.ps1 -Setup <Setup.exe> -Dir <test install folder> [-Colour teal]
param([Parameter(Mandatory = $true)][string]$Setup, [Parameter(Mandatory = $true)][string]$Dir, [string]$Colour = 'teal')
$ErrorActionPreference = 'Stop'
function Show([string]$what, [bool]$ok) { '{0,-4} {1}' -f $(if ($ok) { 'ok' } else { 'FAIL' }), $what }
function KeyExists([Microsoft.Win32.RegistryKey]$root, [string]$path) { $k = $root.OpenSubKey($path); if ($k) { $k.Close(); $true } else { $false } }
function Default([Microsoft.Win32.RegistryKey]$root, [string]$path, [string]$name = '') { $k = $root.OpenSubKey($path); if ($k) { $v = $k.GetValue($name); $k.Close(); $v } else { $null } }
$lnk = Join-Path ([Environment]::GetFolderPath('Programs')) 'VLC media player RT.lnk'
$hkcu = [Microsoft.Win32.Registry]::CurrentUser
$hklm = [Microsoft.Win32.Registry]::LocalMachine
$verbKey = 'Software\Classes\SystemFileAssociations\video\shell\VLCRT.Play'

$p = Start-Process -FilePath $Setup -ArgumentList @('--silent', "`"$Dir`"", '--colour', $Colour) -Wait -PassThru
Show "silent install exit $($p.ExitCode)" ($p.ExitCode -eq 0)
$names = 'purple', 'blue', 'teal', 'green', 'orange', 'red', 'pink', 'gray'
$idx = [array]::IndexOf($names, $Colour.ToLower())
$ic = if ($idx -ge 0) { $idx } else { 8 }
foreach ($f in 'vlc.exe', 'libvlc.dll', 'uninstall.exe', 'VlcRT-icons.dll', 'lua\intf\dumpmeta.luac', 'skins\default.vlt', 'locale\de\LC_MESSAGES\vlc.mo', 'hrtfs\dodeca_and_7channel_3DSL_HRTF.sofa', 'COPYING.txt') {
    Show "file $f" (Test-Path (Join-Path $Dir $f))
}
$look = Default $hkcu 'Software\VLC RT' 'Look'
Show "Look $look (expected $ic)" ($look -eq $ic)
Show 'uninstall entry' (KeyExists $hkcu 'Software\Microsoft\Windows\CurrentVersion\Uninstall\VLC media player RT')
Show 'Open with: VLCRT.mp4' (KeyExists $hkcu 'Software\Classes\VLCRT.mp4\shell\open\command')
$cmd = Default $hkcu 'Software\Classes\VLCRT.mp4\shell\open\command'
Show "open command $cmd" ($cmd -like '*vlc.exe" --started-from-file "%1"')
$ow = $hkcu.OpenSubKey('Software\Classes\.mkv\OpenWithProgids')
Show '.mkv OpenWithProgids has VLCRT.mkv' ($ow -and ($ow.GetValueNames() -contains 'VLCRT.mkv')); if ($ow) { $ow.Close() }
$menuUser = KeyExists $hkcu "$verbKey\command"
$menuMachine = KeyExists $hklm "$verbKey\command"
Show "Play with verb (user $menuUser, machine $menuMachine)" ($menuUser -or $menuMachine)
Show 'Start menu shortcut' (Test-Path $lnk)
# the icons of the look (VlcRT-icons.dll): colour c has the program icon at (c + 1) * 100 + 99, the mp4 icon at + 1
$dll = Join-Path $Dir 'VlcRT-icons.dll'
$saved = Default $hkcu 'Software\VLC RT' 'IconColour'
Show "IconColour $saved (expected $ic)" ($saved -eq $ic)
$lnkIcon = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk).IconLocation
Show "Start menu shortcut icon $lnkIcon" ($lnkIcon -ieq ('{0},-{1}' -f $dll, (($ic + 1) * 100 + 99)))
$mp4Icon = Default $hkcu 'Software\Classes\VLCRT.mp4\DefaultIcon'
Show "mp4 icon $mp4Icon" ($mp4Icon -ieq ('"{0}",-{1}' -f $dll, (($ic + 1) * 100 + 1)))
$mp3Icon = Default $hkcu 'Software\Classes\VLCRT.mp3\DefaultIcon'
Show "mp3 icon $mp3Icon" ($mp3Icon -ieq ('"{0}",-{1}' -f $dll, (($ic + 1) * 100 + 21)))

$p = Start-Process -FilePath (Join-Path $Dir 'uninstall.exe') -ArgumentList @('--uninstall', "`"$Dir`"", '--silent') -Wait -PassThru
Show "silent uninstall exit $($p.ExitCode)" ($p.ExitCode -eq 0)
Start-Sleep -Seconds 4   # the self-delete of uninstall.exe runs a moment later
$left = @()
if (Test-Path $Dir) { $left += Get-ChildItem $Dir -Recurse -Force | ForEach-Object { $_.FullName } }
Show "folder gone (left: $($left.Count))" ($left.Count -eq 0 -and -not (Test-Path $Dir))
Show 'uninstall entry gone' (-not (KeyExists $hkcu 'Software\Microsoft\Windows\CurrentVersion\Uninstall\VLC media player RT'))
Show 'Open with gone' (-not (KeyExists $hkcu 'Software\Classes\VLCRT.mp4'))
$owLeft = $hkcu.OpenSubKey('Software\Classes\.mkv\OpenWithProgids')
Show '.mkv OpenWithProgids clean' (-not $owLeft -or -not ($owLeft.GetValueNames() -contains 'VLCRT.mkv')); if ($owLeft) { $owLeft.Close() }
Show 'Play with verb gone' (-not (KeyExists $hkcu $verbKey) -and -not (KeyExists $hklm $verbKey))
Show 'HKCU\Software\VLC RT gone' (-not (KeyExists $hkcu 'Software\VLC RT'))
Show 'Start menu shortcut gone' (-not (Test-Path $lnk))
if ($left.Count) { $left | Select-Object -First 10 }
