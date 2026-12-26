<#
.SYNOPSIS
  Uninstalls SC4 Turkish Landmarks modules from SimCity 4 Plugins\KaraProduction\TurkishLandmarks.
  Leaves TurkishApartments and all other mods untouched.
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
        if ($c -and (Test-Path $c)) {
            return $c
        }
    }
    return $candidates[0]
}

if (-not $PluginsDir) {
    $PluginsDir = Get-SC4PluginsDir
}

$TargetRoot = Join-Path $PluginsDir "KaraProduction\TurkishLandmarks"

if (-not (Test-Path $TargetRoot)) {
    Write-Host "Nothing to uninstall: '$TargetRoot' does not exist." -ForegroundColor Yellow
    exit 0
}

if ($Module -eq "All") {
    Remove-Item -Path $TargetRoot -Recurse -Force
    Write-Host "[REMOVED] $TargetRoot" -ForegroundColor Green
} else {
    $dst = Join-Path $TargetRoot $Module
    if (Test-Path $dst) {
        Remove-Item -Path $dst -Recurse -Force
        Write-Host "[REMOVED] $dst" -ForegroundColor Green
    } else {
        Write-Host "Module not installed: '$dst'" -ForegroundColor Yellow
    }
}
