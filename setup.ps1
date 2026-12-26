# Downloads the upstream port at a fixed commit and applies the SimGamelabs changes on top.
param([string]$Dir = "C:\nfs-src")
$ErrorActionPreference = "Stop"
function Git-Run { git @args; if ($LASTEXITCODE) { throw "git $args failed" } }
if (Test-Path $Dir) { throw "$Dir already exists. Delete it or pass -Dir <new folder>." }
Git-Run clone -c core.autocrlf=false https://github.com/gangg111/nfsmw-android.git $Dir
Git-Run -C $Dir checkout -b simgamelabs a5c7ee02f9a0d972d0c91450e17f0ba56fe971ab
Git-Run -C $Dir apply "$PSScriptRoot\patches\simgamelabs.patch"
Git-Run -C $Dir add -A
Git-Run -C $Dir -c user.name=Sim -c user.email=sim@localhost commit -m "SimGamelabs changes"
Write-Host "Source ready in $Dir. Now run the builder:"
Write-Host "  .\NFSMW-Android-Builder.exe --source $Dir --ref simgamelabs"
