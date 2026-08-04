$ErrorActionPreference = 'Stop'
$Python = Join-Path $PSScriptRoot '..\.venv\Scripts\python.exe'

& $Python -m ruff check .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Python -m pytest -q
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Python scripts\check_secrets.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Python scripts\smoke.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
