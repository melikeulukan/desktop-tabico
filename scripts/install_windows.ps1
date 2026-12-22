# Create Desktop and Start Menu shortcuts for the desktop pet.
# Run once: powershell -ExecutionPolicy Bypass -File scripts\install_windows.ps1
$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = Split-Path -Parent $scriptDir

$pythonw = (Get-Command pythonw -ErrorAction SilentlyContinue).Source
if (-not $pythonw) { $pythonw = (Get-Command python).Source }

$main = Join-Path $root "main.py"
$icon = Join-Path $root "assets\icon.ico"
$name = "DeskTabico"

$wsh = New-Object -ComObject WScript.Shell

function New-PetShortcut($path) {
    $sc = $wsh.CreateShortcut($path)
    $sc.TargetPath = $pythonw
    $sc.Arguments = '"' + $main + '"'
    $sc.WorkingDirectory = $root
    $sc.IconLocation = $icon
    $sc.Description = "Winter desktop pet"
    $sc.Save()
    Write-Host "Created: $path"
}

$desktop = [Environment]::GetFolderPath("Desktop")
$programs = [Environment]::GetFolderPath("Programs")

New-PetShortcut (Join-Path $desktop "$name.lnk")
New-PetShortcut (Join-Path $programs "$name.lnk")

Write-Host "Done. You can start the pet from the Desktop or Start Menu."
