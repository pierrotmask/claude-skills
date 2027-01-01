# Drive the test phone from the command line.
# Usage: emu.ps1 start | install <apk> | open <pkg> | clear <pkg> | ui | tap <text> | tapxy <x,y> | type <ascii> | back | shot <file.png> | crash | lang <ja-JP|en-US> | wait <text> | run "<cmd arg; cmd arg; ...>" | stop
# run: many steps in one call. It stops at the first step that fails and prints what is on the screen.
param([Parameter(Mandatory)][string]$cmd, [string]$arg)

$sdk = "$env:USERPROFILE\Android\Sdk"
$adb = "$sdk\platform-tools\adb.exe"
$tools = $PSScriptRoot

function Wait-Boot {
    for ($i = 0; $i -lt 120; $i++) {
        if ("$(& $adb -e shell getprop sys.boot_completed 2>$null)".Trim() -eq '1') { return }
        Start-Sleep 2
    }
    throw 'The test phone did not finish booting.'
}

function Get-Nodes {
    # uiautomator writes UTF-8, so pull the file instead of piping it through the console.
    & $adb -e shell rm -f /sdcard/ui.xml
    $r = & $adb -e shell uiautomator dump /sdcard/ui.xml 2>&1
    if ("$r" -notmatch 'dumped') { throw "Screen text unavailable (moving screen?). Use shot and tapxy. $r" }
    $local = Join-Path $env:TEMP 'emu-ui.xml'
    & $adb -e pull /sdcard/ui.xml $local | Out-Null
    [xml]$x = Get-Content $local -Raw -Encoding UTF8
    foreach ($n in $x.SelectNodes('//node')) {
        $label = if ($n.text) { $n.text } else { $n.'content-desc' }
        if (-not $label) { continue }
        $b = [regex]::Matches($n.bounds, '\d+') | ForEach-Object { [int]$_.Value }
        [pscustomobject]@{ Label = $label; X = [int](($b[0] + $b[2]) / 2); Y = [int](($b[1] + $b[3]) / 2) }
    }
}

function Find-Label([string]$text) {
    $all = @(Get-Nodes)
    $hit = @($all | Where-Object { $_.Label -eq $text })
    if (-not $hit) { $hit = @($all | Where-Object { $_.Label.Contains($text) }) }
    if ($hit) { $hit[0] }
}

function Show-Miss([string]$text) {
    $script:failed = $true
    "MISS: $text"
    try { 'on screen: ' + ((@(Get-Nodes) | ForEach-Object { $_.Label }) -join ' / ') } catch { "$_" }
}

function Invoke-Step([string]$cmd, [string]$arg) {
switch ($cmd) {
    'start' {
        if (-not (& $adb devices | Select-String 'emulator-')) {
            Start-Process "$sdk\emulator\emulator.exe" -ArgumentList '-avd Test_Phone -no-metrics' -WindowStyle Minimized
        }
        Wait-Boot; 'ready'
    }
    'install' {
        $r = cmd /c "echo.| `"$tools\install-apk.bat`" `"$arg`" 2>&1" | Select-String 'Success|Failure|failed|fixed|Done'
        $r; if (-not ($r -match 'Done')) { $script:failed = $true }
    }
    'open'    { & $adb -e logcat -c; & $adb -e shell monkey -p $arg -c android.intent.category.LAUNCHER 1 2>&1 | Out-Null }
    'clear'   { & $adb -e shell pm clear $arg }
    'ui'      { Get-Nodes | ForEach-Object { "$($_.X),$($_.Y)`t$($_.Label)" } }
    'tap' {
        $hit = Find-Label $arg
        if (-not $hit) { Show-Miss $arg; return }
        & $adb -e shell input tap $hit.X $hit.Y
        "tapped: $($hit.Label)"
    }
    'wait' {
        # Up to about 20 seconds.
        for ($i = 0; $i -lt 10; $i++) {
            try { $hit = Find-Label $arg } catch { $hit = $null }
            if ($hit) { "seen: $($hit.Label)"; return }
            Start-Sleep 2
        }
        Show-Miss $arg
    }
    'type'    { & $adb -e shell input text ($arg -replace ' ', '%s') }
    'tapxy'   { $p = $arg -split ','; & $adb -e shell input tap $p[0] $p[1] }
    'back'    { & $adb -e shell input keyevent KEYCODE_BACK }
    'shot'    { & $adb -e shell screencap -p /sdcard/shot.png; & $adb -e pull /sdcard/shot.png $arg | Out-Null; $arg }
    'crash'   { $c = & $adb -e logcat -d -b crash; $j = & $adb -e logcat -d -s 'ReactNativeJS:E'; if ($c -or ($j -match ' E ')) { $c; $j } else { 'no crash or JS error' } }
    'lang'    { & $adb -e root | Out-Null; & $adb -e wait-for-device; & $adb -e shell "setprop persist.sys.locale $arg; setprop ctl.restart zygote"; Start-Sleep 20; Wait-Boot; "language: $arg" }
    'stop'    { & $adb -e emu kill }
    default   { throw "Unknown command: $cmd" }
}
}

$script:failed = $false
if ($cmd -eq 'run') {
    foreach ($step in ($arg -split ';')) {
        $step = $step.Trim()
        if (-not $step) { continue }
        $name, $rest = $step -split '\s+', 2
        "> $step"
        try { Invoke-Step $name $rest } catch { "FAILED: $_"; $script:failed = $true }
        if ($script:failed) { "stopped at: $step"; break }
        Start-Sleep -Milliseconds 700
    }
} else {
    # A failure is printed, not thrown, so other commands on the same line still run.
    try { Invoke-Step $cmd $arg } catch { "FAILED: $_"; $script:failed = $true }
}
if ($script:failed) { exit 1 }
