$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw 'Existing virtual environment not found. Run setup.ps1 for a fresh install.' }
if (Test-Path 'data\portfolio.sqlite3') {
    $backup = "data\portfolio-before-v2-$(Get-Date -Format yyyyMMdd-HHmmss).sqlite3.bak"
    Copy-Item 'data\portfolio.sqlite3' $backup
    Write-Host "Database backup: $backup"
}
& $python manage.py makemigrations portfolio
if ($LASTEXITCODE -ne 0) { throw 'Migration generation failed' }
& $python manage.py migrate
if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
& $python manage.py check
if ($LASTEXITCODE -ne 0) { throw 'Django checks failed' }
& $python manage.py test portfolio
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
Write-Host 'Upgrade complete. Open /dashboard/ after starting the server.'
