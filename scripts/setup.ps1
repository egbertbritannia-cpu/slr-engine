$ErrorActionPreference = "Stop"
$env:PYTHONUTF8 = "1"
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
if (-not (Test-Path -LiteralPath ".venv\Scripts\python.exe")) {
    if ($env:SLR_PYTHON) {
        & $env:SLR_PYTHON -m venv .venv
    } elseif (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3 -m venv .venv
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        & python -m venv .venv
    } else {
        throw "Cần Python 3.11 trở lên. Cài Python hoặc đặt SLR_PYTHON đến python.exe."
    }
    if ($LASTEXITCODE -ne 0) { throw "Không tạo được môi trường Python." }
}
& .venv\Scripts\python.exe -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"
if ($LASTEXITCODE -ne 0) { throw "Môi trường .venv cần Python 3.11 trở lên." }
if (Test-Path -LiteralPath "requirements.lock") {
    & .venv\Scripts\python.exe -m pip install -r requirements.lock
    if ($LASTEXITCODE -ne 0) { throw "Cài phiên bản thư viện đã khóa không thành công." }
}
& .venv\Scripts\python.exe -m pip install . --no-deps
if ($LASTEXITCODE -ne 0) { throw "Cài thư viện không thành công." }
