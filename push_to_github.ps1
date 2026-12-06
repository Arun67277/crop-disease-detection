$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot

$gh = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (-not $gh) { $gh = "C:\Program Files\GitHub CLI\gh.exe" }

$git = (Get-Command git -ErrorAction SilentlyContinue).Source
if (-not $git) {
    $git = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Git.MinGit*" -Recurse -Filter "git.exe" | Select-Object -First 1).FullName
}

if (-not $git) {
    Write-Error "git.exe not found. Please restart PowerShell or install Git."
    exit 1
}
$env:PATH = "$(Split-Path $git);$env:PATH"

& $gh auth status *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "------------------------------------------------------------" -ForegroundColor Yellow
    Write-Host "1. Copy the 8-character code shown below." -ForegroundColor Yellow
    Write-Host "2. Press ENTER to open github.com in your browser." -ForegroundColor Yellow
    Write-Host "3. Paste the code and click Authorize GitHub CLI." -ForegroundColor Yellow
    Write-Host "------------------------------------------------------------" -ForegroundColor Yellow
    & $gh auth login --hostname github.com --git-protocol https --web
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$remotes = & $git remote
if ($remotes -notcontains "origin") {
    Write-Host "Creating GitHub repository 'Arun67277/agrosense-plantdoc' and pushing 'main'..." -ForegroundColor Cyan
    & $gh repo create Arun67277/agrosense-plantdoc --public --source . --remote origin --push
} else {
    Write-Host "Pushing 'main' to https://github.com/Arun67277/agrosense-plantdoc..." -ForegroundColor Cyan
    & $git push -u origin main
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Repository pushed! Opening Render Dashboard to deploy..." -ForegroundColor Green
Start-Process "https://dashboard.render.com/select-repo?type=blueprint"
