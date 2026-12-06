$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$gh = (Get-Command gh -ErrorAction SilentlyContinue).Source
if (-not $gh) { $gh = "C:\Program Files\GitHub CLI\gh.exe" }

$git = (Get-Command git -ErrorAction SilentlyContinue).Source
if (-not $git) {
    $git = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Git.MinGit*" -Recurse -Filter "git.exe" | Select-Object -First 1).FullName
}

if (-not (& $gh auth status 2>$null)) {
    Write-Host "Logging into GitHub via browser..." -ForegroundColor Cyan
    & $gh auth login --web --git-protocol https
}

$remotes = & $git remote
if ($remotes -notcontains "origin") {
    Write-Host "Creating GitHub repository 'agrosense-plantdoc' and pushing 'main'..." -ForegroundColor Cyan
    & $gh repo create agrosense-plantdoc --public --source . --remote origin --push
} else {
    Write-Host "Pushing 'main' to existing origin..." -ForegroundColor Cyan
    & $git push -u origin main
}

Write-Host "Opening Render Dashboard to deploy your Blueprint..." -ForegroundColor Green
Start-Process "https://dashboard.render.com/select-repo?type=blueprint"
