# Downloads the upstream port at a fixed commit and applies the SimGamelabs changes on top.
# Optional: your own sim_icon.png and sim_background.jpg next to this script are built into your APK.
param([string]$Dir = "C:\nfs-src")
$ErrorActionPreference = "Stop"
function Git-Run { git @args; if ($LASTEXITCODE) { throw "git $args failed" } }
if (Test-Path $Dir) { throw "$Dir already exists. Delete it or pass -Dir <new folder>." }

$icon = Join-Path $PSScriptRoot "sim_icon.png"
$background = Join-Path $PSScriptRoot "sim_background.jpg"
if (Test-Path $icon) {
    $head = [IO.File]::ReadAllBytes($icon)
    if ($head.Length -lt 8 -or $head[0] -ne 0x89 -or $head[1] -ne 0x50) { throw "sim_icon.png is not a real PNG file. Save it as PNG, do not just rename it." }
}

Git-Run clone -c core.autocrlf=false https://github.com/gangg111/nfsmw-android.git $Dir
Git-Run -C $Dir checkout -b simgamelabs a5c7ee02f9a0d972d0c91450e17f0ba56fe971ab
Git-Run -C $Dir apply (Join-Path $PSScriptRoot "patches/simgamelabs.patch")

$main = Join-Path (Resolve-Path $Dir) "android/app/src/main"
$assets = Join-Path $main "assets"
New-Item -ItemType Directory -Force $assets | Out-Null
if (Test-Path $icon) {
    Copy-Item $icon (Join-Path $assets "sim_icon.png")
    # The same picture as the home screen icon, on white, inside the launcher's safe area.
    $drawables = Join-Path $main "res/drawable-nodpi"
    New-Item -ItemType Directory -Force $drawables | Out-Null
    Copy-Item $icon (Join-Path $drawables "sim_user_icon.png")
    $xml = @'
<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/white" />
    <foreground><inset android:drawable="@drawable/sim_user_icon" android:inset="14dp" /></foreground>
</adaptive-icon>
'@
    foreach ($name in "ic_launcher.xml", "ic_launcher_round.xml") {
        Set-Content -Path (Join-Path $main "res/mipmap-anydpi-v26/$name") -Value $xml -Encoding ascii
    }
    Write-Host "Using your sim_icon.png"
}
if (Test-Path $background) {
    Copy-Item $background (Join-Path $assets "sim_background.jpg")
    Write-Host "Using your sim_background.jpg"
}

Git-Run -C $Dir add -A
Git-Run -C $Dir -c user.name=Sim -c user.email=sim@localhost commit -q -m "SimGamelabs changes"
Write-Host "Source ready in $Dir. Now run the builder:"
Write-Host "  .\NFSMW-Android-Builder.exe --source $Dir --ref simgamelabs"
