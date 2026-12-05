$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = if ($env:SLR_PYTHON) { $env:SLR_PYTHON } else { Join-Path $projectRoot ".venv\Scripts\python.exe" }
if (-not (Test-Path -LiteralPath $python)) {
    throw "Không tìm thấy Python. Hãy chạy scripts/setup.ps1 hoặc đặt SLR_PYTHON."
}
Set-Location -LiteralPath $projectRoot
$sourcePath = Join-Path $projectRoot "src"
$env:PYTHONPATH = if ($env:PYTHONPATH) { "$sourcePath$([IO.Path]::PathSeparator)$env:PYTHONPATH" } else { $sourcePath }
$worker = Start-Process -FilePath $python -ArgumentList @("-m", "slr_engine.core.worker") -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru
try {
& $python -m streamlit run src/slr_engine/ui/app.py --server.address 127.0.0.1 --server.headless true --server.fileWatcherType none
} finally {
    if ($worker -and -not $worker.HasExited) { Stop-Process -Id $worker.Id }
}
