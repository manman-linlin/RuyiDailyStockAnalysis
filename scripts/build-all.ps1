$ErrorActionPreference = 'Stop'

Write-Host '=== 如意金股 Desktop Build ==='

& "${PSScriptRoot}\build-backend.ps1"
& "${PSScriptRoot}\build-desktop.ps1"

Write-Host 'All builds completed.'
