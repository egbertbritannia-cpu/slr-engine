$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Chưa có môi trường .venv. Hãy chạy scripts/setup.ps1."
}
Set-Location -LiteralPath $projectRoot
$worker = Start-Process -FilePath $python -ArgumentList @("-m", "slr_engine.core.worker") -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru
try {
& $python -m streamlit run src/slr_engine/ui/app.py --server.address 127.0.0.1
} finally {
    if ($worker -and -not $worker.HasExited) { Stop-Process -Id $worker.Id }
}
