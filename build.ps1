<#
.SYNOPSIS
  Builds SC4 Turkish Landmarks (V0.1 Galata Kulesi prototype) end-to-end:
  1. Generates procedural textures
  2. Builds Blender scene + renders showcase & all 5x4x2 SC4 views
  3. Compiles SC4Model (via fshgen), SC4Desc, SC4Lot
  4. Generates comparison & zoom sheets
  5. Runs static DBPF validation
#>
param(
    [ValidateSet("preview", "full", "all", "package-only")]
    [string]$Mode = "all"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BlenderExe = "C:\Users\Excalibur\tools\blender-4.5.9-windows-x64\blender.exe"

if (-not (Test-Path $BlenderExe)) {
    $cmd = Get-Command blender -ErrorAction SilentlyContinue
    if ($cmd) { $BlenderExe = $cmd.Source } else { Write-Error "Blender not found." }
}

if ($Mode -ne "package-only") {
    Write-Host "=== 1. Generating textures ===" -ForegroundColor Cyan
    py -3.12 (Join-Path $RepoRoot "scripts\generate_galata_textures.py")

    Write-Host "=== 2. Running Blender build & render ($Mode) ===" -ForegroundColor Cyan
    & $BlenderExe --background --python-exit-code 1 --python (Join-Path $RepoRoot "scripts\build_galata_tower.py") -- --mode $Mode
}

if ($Mode -in @("full", "all", "package-only")) {
    Write-Host "=== 3. Building SC4Model / SC4Desc / SC4Lot ===" -ForegroundColor Cyan
    py -3.12 (Join-Path $RepoRoot "scripts\build_sc4_landmark.py")

    Write-Host "=== 4. Building review & comparison sheets ===" -ForegroundColor Cyan
    py -3.12 (Join-Path $RepoRoot "scripts\make_comparisons.py")

    Write-Host "=== 5. Validating DBPF packages ===" -ForegroundColor Cyan
    py -3.12 (Join-Path $RepoRoot "scripts\validate_sc4_package.py")
}
Write-Host "`nBuild completed." -ForegroundColor Green
