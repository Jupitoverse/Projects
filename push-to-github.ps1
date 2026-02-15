# Push all projects to GitHub
# 1. Create a new repo at https://github.com/new (no README)
# 2. Edit $repoUrl below with your repo URL
# 3. Run: .\push-to-github.ps1

$ErrorActionPreference = "Stop"
$repoUrl = "https://github.com/Jupitoverse/Projects.git"

Set-Location $PSScriptRoot

if (-not (Test-Path .git)) {
    Write-Host "Initializing git repo..."
    git init
}

$remote = git remote get-url origin 2>$null
if (-not $remote) {
    Write-Host "Adding remote origin..."
    git remote add origin $repoUrl
} else {
    Write-Host "Setting remote origin to $repoUrl"
    git remote set-url origin $repoUrl
}

Write-Host "Staging all files..."
git add .

Write-Host "Committing..."
git commit -m "Upload all projects" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Nothing to commit, or commit failed. Try: git status"
}

Write-Host "Pushing to GitHub..."
git branch -M main 2>$null
git push -u origin main

Write-Host "Done. Check your repo at: $repoUrl"
