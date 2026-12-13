$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$env:PIP_CACHE_DIR = 'F:\RK_Python_Projects\Shared_Resources\Python_Cache'
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed' }
}
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
& $python manage.py makemigrations portfolio
if ($LASTEXITCODE -ne 0) { throw 'Migration generation failed' }
& $python manage.py migrate
if ($LASTEXITCODE -ne 0) { throw 'Migration failed' }
& $python manage.py check
if ($LASTEXITCODE -ne 0) { throw 'Django checks failed' }
& $python manage.py test portfolio
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
& $python manage.py seed_demo
if ($LASTEXITCODE -ne 0) { throw 'Sample data setup failed' }
Write-Host 'Setup complete. Create your administrator with manage.py createsuperuser.'
