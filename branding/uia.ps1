# VLC RT branding: open a menu item of one program's window through UI Automation (no keyboard or mouse input on
# the shared desktop: the program is driven through its own accessibility interface).
#   powershell -File uia.ps1 <hwnd> <menu> [<item>]     e.g. 12345 Tools Preferences   (item missing: menu stays open)
param([long]$hwnd, [string]$menu, [string]$item = '')
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
$AE = [System.Windows.Automation.AutomationElement]
$TS = [System.Windows.Automation.TreeScope]
function Find-Named($root, [string]$name) {
    $c = New-Object System.Windows.Automation.PropertyCondition($AE::NameProperty, $name)
    $e = $root.FindFirst($TS::Descendants, $c)
    if (-not $e) {   # Qt names menu items with their mnemonic "&": try without it
        $all = $root.FindAll($TS::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
        foreach ($x in $all) { if (($x.Current.Name -replace '&', '') -eq $name) { return $x } }
    }
    return $e
}
function Open-Element($e) {
    $p = $null
    if ($e.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$p)) { $p.Expand(); return }
    if ($e.TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$p)) { $p.Invoke(); return }
    throw "no pattern to open $($e.Current.Name)"
}
$root = $AE::FromHandle([IntPtr]$hwnd)
$m = Find-Named $root $menu
if (-not $m) { throw "no menu $menu" }
Open-Element $m
if ($item) {
    Start-Sleep -Milliseconds 600
    # the open menu is its own top-level window of the same process
    $pid0 = $root.Current.ProcessId
    $c = New-Object System.Windows.Automation.PropertyCondition($AE::ProcessIdProperty, $pid0)
    $wins = $AE::RootElement.FindAll($TS::Children, $c)
    $done = $false
    foreach ($w in $wins) {
        $it = Find-Named $w $item
        if ($it) { Open-Element $it; $done = $true; break }
    }
    if (-not $done) { throw "no item $item" }
}
'ok'
