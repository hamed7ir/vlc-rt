# vlc rt pgo, the interface part on the build server (the x64 training, 12-03): the counting vlc with its qt
# interface (the rt look, then vlc classic), driven through ui automation: its own menus, dialogs and tabs, no
# keyboard or mouse input on the shared desktop. then the skins2 interface. what run-pgo-ui.cmd asks a person to do.
# counts: <results>\vlc-%m.profraw, like run-pgo-ui.cmd; snapshots go there too (not into Pictures).
#   powershell -ExecutionPolicy Bypass -File ui-tour-server.ps1 <kit dir> <results dir (new)> [-Parts rt,classic,skins2]
# parts: rt (the whole rt-look tour), rt2 (only its second half: the modal dialogs, view, playlist; 12-03 rerun after
# the first run stopped at the modal Open File dialog), classic, skins2.
# 12-03 lessons: a modal dialog (Open File, Open Media, Convert) keeps InvokePattern.Invoke from returning (uia
# times out after ~20 s), so those menu items are invoked on a helper runspace and the dialog is then cancelled;
# vlc's qt dialogs are found by their titles (they can exist hidden before); every step has its own try/catch.
param([Parameter(Mandatory = $true)][string]$Kit, [Parameter(Mandatory = $true)][string]$Res,
      [string[]]$Parts = @('rt', 'classic', 'skins2'))
$ErrorActionPreference = 'Stop'
# powershell -File passes "-Parts rt2,classic" as one string
$Parts = @($Parts | ForEach-Object { $_ -split ',' } | Where-Object { $_ })
if (Test-Path $Res) { throw "$Res exists" }
New-Item -ItemType Directory $Res | Out-Null
$Kit = (Resolve-Path $Kit).Path
$Res = (Resolve-Path $Res).Path
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Add-Type -Namespace VlcRt -Name W -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool PostMessage(System.IntPtr h, uint m, System.IntPtr w, System.IntPtr l);
[DllImport("user32.dll")] public static extern bool IsWindowVisible(System.IntPtr h);
[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(System.IntPtr h, out uint pid);
[DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassName(System.IntPtr h, System.Text.StringBuilder s, int n);
public delegate bool EnumProc(System.IntPtr h, System.IntPtr l);
[DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, System.IntPtr l);
'@
$AE = [System.Windows.Automation.AutomationElement]
$TS = [System.Windows.Automation.TreeScope]
$TC = [System.Windows.Automation.Condition]::TrueCondition
$bin = Join-Path $Kit 'bin'
$env:PWD = $bin                     # vlc's cygwin check: without PWD it can open its own console
$env:LLVM_PROFILE_FILE = Join-Path $Res 'vlc-%m.profraw'
$log = Join-Path $Res 'ui.log'
function Log([string]$s) { $l = "$(Get-Date -Format HH:mm:ss) $s"; Add-Content -Path $log -Value $l; Write-Host $l }

function Wins([int]$procId) {
    $c = New-Object System.Windows.Automation.PropertyCondition($AE::ProcessIdProperty, $procId)
    @($AE::RootElement.FindAll($TS::Children, $c))
}
function Find-Named($root, [string]$name) {
    $c = New-Object System.Windows.Automation.PropertyCondition($AE::NameProperty, $name)
    $e = $root.FindFirst($TS::Descendants, $c)
    if ($e) { return $e }
    # qt keeps the mnemonic "&" in some names
    foreach ($x in $root.FindAll($TS::Descendants, $TC)) { if (($x.Current.Name -replace '&', '') -eq $name) { return $x } }
    return $null
}
function Act($e) {
    $p = $null
    if ($e.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$p)) { $p.Expand(); return }
    if ($e.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$p)) { $p.Invoke(); return }
    if ($e.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$p)) { $p.Select(); return }
    if ($e.TryGetCurrentPattern([System.Windows.Automation.TogglePattern]::Pattern, [ref]$p)) { $p.Toggle(); return }
    throw "no pattern for $($e.Current.Name)"
}
# Invoke on a helper runspace: the menu action may run a modal dialog and not return until it closes
function Act-Async($e) {
    $ps = [powershell]::Create()
    [void]$ps.AddScript({
        param($el)
        $p = $null
        try { if ($el.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$p)) { $p.Invoke() } } catch { }
    }).AddArgument($e)
    return [pscustomobject]@{ ps = $ps; h = $ps.BeginInvoke() }
}
function Collapse($e) {
    $p = $null
    try { if ($e.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$p)) { $p.Collapse() } } catch { }
}
function Close-Win($w) {
    $p = $null
    try { if ($w.TryGetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern, [ref]$p)) { $p.Close(); return $true } } catch { }
    return $false
}
# cancel the native dialogs (#32770: the file dialogs) of the process
function Cancel-NativeDialogs([int]$procId) {
    $found = New-Object System.Collections.Generic.List[System.IntPtr]
    $cb = [VlcRt.W+EnumProc] {
        param($h, $l)
        $p = 0
        [void][VlcRt.W]::GetWindowThreadProcessId($h, [ref]$p)
        if ($p -eq $procId -and [VlcRt.W]::IsWindowVisible($h)) {
            $sb = New-Object System.Text.StringBuilder 64
            [void][VlcRt.W]::GetClassName($h, $sb, 64)
            if ($sb.ToString() -eq '#32770') { $found.Add($h) }
        }
        return $true
    }
    [void][VlcRt.W]::EnumWindows($cb, [IntPtr]::Zero)
    foreach ($h in $found) { [void][VlcRt.W]::PostMessage($h, 0x0111, [IntPtr]2, [IntPtr]::Zero) }   # WM_COMMAND IDCANCEL
    return $found.Count
}
# a menu path of the main window: menu, item[, sub item]; -Async: the last item on a helper runspace
function Menu($main, [string[]]$path, [switch]$Async) {
    $m = $null
    try {
        $m = Find-Named $main $path[0]
        if (-not $m) { Log "  no menu $($path[0])"; return $null }
        Act $m
        for ($i = 1; $i -lt $path.Count; $i++) {
            Start-Sleep -Milliseconds 700
            $hit = $null
            foreach ($w in (Wins $main.Current.ProcessId)) { $hit = Find-Named $w $path[$i]; if ($hit) { break } }
            if (-not $hit) { Log "  no item $($path -join ' > ')"; Collapse $m; return $null }
            if ($Async -and $i -eq $path.Count - 1) { return (Act-Async $hit) }
            Act $hit
        }
        return $true
    } catch {
        Log "  $($path -join ' > '): $($_.Exception.Message)"
        if ($m) { Collapse $m }
        return $null
    }
}
# vlc's dialogs with a parent (effects, preferences, open media) are owned windows: ui automation shows them as
# children of the main window, not of the desktop (12-03 probe)
function Wait-Title($main, [string]$title, [int]$timeout = 8) {
    $procId = $main.Current.ProcessId
    $wc = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [System.Windows.Automation.ControlType]::Window)
    $end = (Get-Date).AddSeconds($timeout)
    while ((Get-Date) -lt $end) {
        foreach ($w in (Wins $procId)) { if ($w.Current.Name -like "$title*") { return $w } }
        try { foreach ($w in $main.FindAll($TS::Children, $wc)) { if ($w.Current.Name -like "$title*") { return $w } } } catch { }
        Start-Sleep -Milliseconds 400
    }
    return $null
}
# open a dialog through a menu path, find it by its title, act on named controls (tabs, list items), close it
function Dialog($main, [string[]]$path, [string]$title, [string[]]$clicks = @(), [int]$stay = 3, [switch]$Modal) {
    try {
        $procId = $main.Current.ProcessId
        $r = Menu $main $path -Async:$Modal
        if (-not $r) { return }
        $d = Wait-Title $main $title
        if (-not $d) {
            Log "  $($path -join ' > '): no window '$title'"
        } else {
            Log "  $($path -join ' > '): $($d.Current.Name)"
            foreach ($c in $clicks) {
                try { $e = Find-Named $d $c; if ($e) { Act $e; Start-Sleep -Milliseconds 900 } else { Log "   no $c" } }
                catch { Log "   $c : $($_.Exception.Message)" }
            }
            Start-Sleep -Seconds $stay
            [void](Close-Win $d)
        }
        if ($Modal) {
            Start-Sleep -Seconds 1
            $n = Cancel-NativeDialogs $procId
            if ($n) { Log "   cancelled $n native dialog(s)" }
            if ($r.h -and -not $r.h.AsyncWaitHandle.WaitOne(20000)) { Log '   modal dialog still open after 20 s' }
            if ($r.ps) { $r.ps.Dispose() }
        }
        Start-Sleep -Seconds 1
    } catch { Log "  $($path -join ' > '): $($_.Exception.Message)" }
}
function Step([string]$what, [scriptblock]$sb) {
    try { & $sb } catch { Log "  $what : $($_.Exception.Message)" }
}
function Q([string]$a) { if ($a -match '[\s"]') { '"' + ($a -replace '"', '\"') + '"' } else { $a } }
function Start-Vlc([string[]]$a) {
    $line = ($a | ForEach-Object { Q $_ }) -join ' '
    Start-Process -FilePath (Join-Path $bin 'vlc.exe') -ArgumentList $line -WorkingDirectory $bin -PassThru
}
function Wait-Main($p, [int]$timeout = 60) {
    $end = (Get-Date).AddSeconds($timeout)
    while ((Get-Date) -lt $end) {
        if ($p.HasExited) { return $null }
        foreach ($w in (Wins $p.Id)) { if ($w.Current.Name -like '*VLC media player*') { return $w } }
        Start-Sleep -Milliseconds 500
    }
    return $null
}
# a clean exit writes the counts; a killed vlc writes none
function End-Vlc($p, [string]$what, [int]$wait = 60) {
    if (-not $p.WaitForExit($wait * 1000)) {
        Log "  $what still running: cancelling dialogs, closing its windows"
        [void](Cancel-NativeDialogs $p.Id)
        Start-Sleep -Seconds 2
        foreach ($w in (Wins $p.Id)) { if ($w.Current.Name -notlike '*VLC media player*') { [void](Close-Win $w) } }
        foreach ($w in (Wins $p.Id)) { [void](Close-Win $w) }
        if (-not $p.WaitForExit(45000)) { Log "  $what hangs: stopped (pid $($p.Id)), its counts are lost"; Stop-Process -Id $p.Id -Force }
    }
    Log "$what exit code $($p.ExitCode)"
}
function Quit($main, $p, [string]$what) {
    if (-not (Menu $main @('Media', 'Quit'))) { [void](Close-Win $main) }
    End-Vlc $p $what
}

$common = @('--ignore-config', '--no-qt-privacy-ask', '--no-media-library', '-A', 'afile', '--audiofile-file=NUL',
            '--no-qt-video-autoresize', "--snapshot-path=$Res", '--log-verbose=1', '--file-logging')
$clips = Join-Path $Kit 'clips'
$c1 = Join-Path $clips '01_h264-aac_mp4.mp4'
Log "vlc rt pgo, interface tour on the server, $Kit, parts $($Parts -join ',')"

if ($Parts -contains 'rt' -or $Parts -contains 'rt2') {
    # qt, the rt look (purple, what setup gives): the clips folder as the playlist
    $p = Start-Vlc ($common + @('--qt-rt-look=0', "--logfile=$Res\vlc-qt-rt.txt", $clips))
    $main = Wait-Main $p
    if (-not $main) { Log 'qt rt: no main window'; End-Vlc $p 'qt rt' 5 } else {
        Log 'qt, rt look'
        Start-Sleep -Seconds 8
        if ($Parts -contains 'rt') {
            Step 'playback' {
                [void](Menu $main @('Playback', 'Jump Forward')); Start-Sleep -Seconds 2
                [void](Menu $main @('Playback', 'Jump Forward')); Start-Sleep -Seconds 2
                [void](Menu $main @('Playback', 'Jump Backward')); Start-Sleep -Seconds 2
                [void](Menu $main @('Audio', 'Increase Volume')); Start-Sleep -Seconds 1
                [void](Menu $main @('Audio', 'Decrease Volume')); Start-Sleep -Seconds 1
                [void](Menu $main @('Audio', 'Mute')); Start-Sleep -Seconds 1
                [void](Menu $main @('Audio', 'Mute')); Start-Sleep -Seconds 1
                [void](Menu $main @('Playback', 'Speed', 'Faster')); Start-Sleep -Seconds 4
                [void](Menu $main @('Playback', 'Speed', 'Normal Speed')); Start-Sleep -Seconds 2
                [void](Menu $main @('Video', 'Take Snapshot')); Start-Sleep -Seconds 2
            }
            Dialog $main @('Tools', 'Media Information') 'Current Media Information' @('General', 'Extra Metadata', 'Codec', 'Statistics') 5
            Dialog $main @('Tools', 'Codec Information') 'Current Media Information'
            Dialog $main @('Tools', 'Messages') 'Messages'
            Dialog $main @('Tools', 'Plugins and extensions') 'Plugins and extensions'
            Dialog $main @('Media', 'Open File...') 'Select one or more files to open' -Modal
        }
        # (rt2 starts here) dialogs the first run left open or never reached
        Dialog $main @('Tools', 'Effects and Filters') 'Adjustments and Effects' @('Equalizer', 'Compressor', 'Spatializer', 'Video Effects', 'Essential', 'Crop', 'Colors', 'Geometry', 'Overlay', 'Advanced', 'Synchronization')
        Dialog $main @('Tools', 'Track Synchronization') 'Adjustments and Effects'
        Dialog $main @('Tools', 'Preferences') 'Simple Preferences' @('Interface', 'Audio', 'Video', 'Subtitles / OSD', 'Input / Codecs', 'Hotkeys', 'All') 4
        Dialog $main @('Media', 'Open Network Stream...') 'Open Media' -Modal
        Dialog $main @('Media', 'Convert / Save...') 'Open Media' -Modal
        Dialog $main @('Help', 'About') 'About'
        Step 'view' {
            [void](Menu $main @('View', 'Playlist')); Start-Sleep -Seconds 3
            [void](Menu $main @('View', 'Playlist')); Start-Sleep -Seconds 2
            [void](Menu $main @('View', 'Advanced Controls')); Start-Sleep -Seconds 2
            [void](Menu $main @('View', 'Advanced Controls')); Start-Sleep -Seconds 1
            [void](Menu $main @('View', 'Status Bar')); Start-Sleep -Seconds 2
            [void](Menu $main @('View', 'Status Bar')); Start-Sleep -Seconds 1
        }
        # the other clips of the playlist, the subtitle ones too
        Step 'next' { for ($i = 0; $i -lt 10; $i++) { [void](Menu $main @('Playback', 'Next')); Start-Sleep -Seconds 6 } }
        Quit $main $p 'qt rt'
    }
}

if ($Parts -contains 'classic') {
    # qt, vlc classic: vlc's own style, the dialogs again
    $p = Start-Vlc ($common + @('--qt-rt-look=8', "--logfile=$Res\vlc-qt-classic.txt", $c1))
    $main = Wait-Main $p
    if (-not $main) { Log 'qt classic: no main window'; End-Vlc $p 'qt classic' 5 } else {
        Log 'qt, vlc classic'
        Start-Sleep -Seconds 6
        Dialog $main @('Tools', 'Preferences') 'Simple Preferences' @('Interface', 'Video', 'All') 3
        Dialog $main @('Tools', 'Effects and Filters') 'Adjustments and Effects' @('Equalizer', 'Video Effects')
        Dialog $main @('Tools', 'Media Information') 'Current Media Information' @('Codec', 'Statistics')
        Quit $main $p 'qt classic'
    }
}

if ($Parts -contains 'skins2') {
    # skins2 with clip 01, 20 s
    Log 'skins2'
    $p = Start-Vlc ($common + @('-I', 'skins2', '--play-and-exit', '--run-time=20', "--logfile=$Res\vlc-skins2.txt", $c1))
    End-Vlc $p 'skins2' 120
}
Log 'done'
