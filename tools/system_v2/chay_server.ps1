param(
    [switch]$RestoreClean,
    [string]$Precondition = "",
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$DataDir = Join-Path $RepoRoot ".wb_cache\system_data"
$PythonExe = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$ManagePy = Join-Path $RepoRoot "src\manage.py"
$RestorePy = Join-Path $PSScriptRoot "khoi_phuc.py"
$PrecondPy = Join-Path $PSScriptRoot "tien_dieu_kien.py"

$env:PRETALX_DATA_DIR = $DataDir
$env:DJANGO_SETTINGS_MODULE = "System_v2.st_settings"
$env:PYTHONPATH = "$(Join-Path $RepoRoot 'kiemthu_tests');$(Join-Path $RepoRoot 'src')"

if ($RestoreClean) {
    & $PythonExe $RestorePy
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

if ($Precondition -ne "") {
    & $PythonExe $PrecondPy $Precondition
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Write-Host "Starting pretalx server at http://127.0.0.1:$Port/ (PRETALX_DATA_DIR=$DataDir)"
& $PythonExe $ManagePy runserver "127.0.0.1:$Port" --noreload
