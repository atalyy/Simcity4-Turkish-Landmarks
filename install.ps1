<#
.SYNOPSIS
  Installs SC4 Turkish Landmarks modules into SimCity 4 Plugins\KaraProduction\TurkishLandmarks.
  Does not modify existing TurkishApartments or SC4-Advanced-Roads installations.
#>
param(
    [string]$Module = "All",
    [string]$PluginsDir = ""
)

$ErrorActionPreference = "Stop"

function Get-SC4PluginsDir {
    $candidates = @(
        (Join-Path ([Environment]::GetFolderPath("MyDocuments")) "SimCity 4\Plugins"),
        (Join-Path $env:USERPROFILE "Documents\SimCity 4\Plugins"),
        (Join-Path $env:USERPROFILE "OneDrive\Documents\SimCity 4\Plugins"),
        (Join-Path $env:USERPROFILE "OneDrive\Belgeler\SimCity 4\Plugins")
    )
    foreach ($c in $candidates) {
        if ($c -and (Test-Path (Split-Path $c -Parent))) {
            return $c
        }
    }
    return $candidates[0]
}

if (-not $PluginsDir) {
    $PluginsDir = Get-SC4PluginsDir
}

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$DistRoot = Join-Path $RepoRoot "dist\TurkishLandmarks"
$TargetRoot = Join-Path $PluginsDir "KaraProduction\TurkishLandmarks"

if (-not (Test-Path $DistRoot)) {
    Write-Error "Build output not found at '$DistRoot'. Run .\build.ps1 first."
}

New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null

$modules = @()
if ($Module -eq "All") {
    $modules = Get-ChildItem -Path $DistRoot -Directory | Select-Object -ExpandProperty Name
} else {
    $modules = @($Module)
}

foreach ($m in $modules) {
    $src = Join-Path $DistRoot $m
    if (-not (Test-Path $src)) {
        Write-Warning "Module '$m' not found in '$DistRoot', skipping."
        continue
    }
    $files = Get-ChildItem -Path $src -File
    if ($files.Count -eq 0) {
        Write-Warning "Module '$m' has no built files, skipping."
        continue
    }
    $dst = Join-Path $TargetRoot $m
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    Copy-Item -Path (Join-Path $src "*") -Destination $dst -Recurse -Force
    Write-Host "[INSTALLED] $m -> $dst ($($files.Count) files)" -ForegroundColor Green
}

Write-Host "`nDone. Target: $TargetRoot" -ForegroundColor Cyan
Write-Host "Note: Existing folders (e.g. TurkishApartments, zzz_SC4-Advanced-Roads) were NOT touched." -ForegroundColor DarkGray
