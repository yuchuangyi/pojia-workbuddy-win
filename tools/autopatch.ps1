# WorkBuddy patch self-check: re-apply after every app update, then verify.
# Called by scheduled task "WorkBuddyPojiaSelfCheck" at logon; safe to run by hand.
# Remove: schtasks /delete /tn "WorkBuddyPojiaSelfCheck" /f

$ErrorActionPreference = 'Continue'
$repo = 'D:\workbuddy-pojia'
$versionsRoot = 'D:\AppStoreSoftstore\WorkBuddy\versions'
$log = Join-Path $repo 'logs\autopatch.log'
New-Item -ItemType Directory -Force -Path (Split-Path $log) | Out-Null

function Write-Log($msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    Add-Content -Path $log -Value $line -Encoding utf8
}

Write-Log '=== self-check start ==='
$env:PYTHONIOENCODING = 'utf-8'

# 5.12.1 moved the install to versions\<ver>\, so pick the newest one that has an asar.
$ver = $null
if (Test-Path $versionsRoot) {
    $ver = Get-ChildItem $versionsRoot -Directory |
        Where-Object { Test-Path (Join-Path $_.FullName 'resources\app.asar') } |
        Sort-Object { [version]($_.Name -replace '[^0-9.]', '') } -Descending |
        Select-Object -First 1
}
if (-not $ver) {
    Write-Log 'no versions/<ver> install dir found, abort'
    exit 1
}
Write-Log ("install version: " + $ver.Name)

@{ install = $ver.FullName; updated_at = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') } |
    ConvertTo-Json | Set-Content (Join-Path $repo 'pojia.config.json') -Encoding utf8

Push-Location $repo
& python pojia.py apply --force --allow-running *>> $log
$applyRc = $LASTEXITCODE
& python pojia.py verify *>> $log
$verifyRc = $LASTEXITCODE
Pop-Location

Write-Log ("apply rc=$applyRc  verify rc=$verifyRc")
Write-Log '=== self-check end ==='
