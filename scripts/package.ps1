param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^[0-9A-Za-z][0-9A-Za-z.-]*$')]
    [string]$Version
)
$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path -LiteralPath (Split-Path -Parent $PSScriptRoot)).Path
$outputDirectory = Join-Path $projectRoot "dist"
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
$output = Join-Path $outputDirectory "slr-engine-$Version.zip"
if (Test-Path -LiteralPath $output) { throw "Gói $output đã tồn tại." }
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$paths = @("src", "scripts", "README.md", "pyproject.toml", "requirements.lock",
           "docs/windows-install.md", "docs/superpowers/specs/2026-12-04-slr-engine-mvp-design.md")
$zip = [System.IO.Compression.ZipFile]::Open($output, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($relative in $paths) {
        $path = Join-Path $projectRoot $relative
        if (-not (Test-Path -LiteralPath $path)) { throw "Thiếu file hoặc thư mục $relative." }
        $item = Get-Item -LiteralPath $path
        $files = if ($item.PSIsContainer) { Get-ChildItem -LiteralPath $path -File -Recurse } else { @($item) }
        foreach ($file in $files) {
            if ($file.FullName -match '[\\/]__pycache__[\\/]' -or $file.Extension -eq ".pyc") { continue }
            $entry = $file.FullName.Substring($projectRoot.Length).TrimStart([char[]]"\/").Replace("\", "/")
            [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $file.FullName, $entry) | Out-Null
        }
    }
} finally {
    $zip.Dispose()
}
$hash = (Get-FileHash -LiteralPath $output -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -LiteralPath "$output.sha256" -Value "$hash  $(Split-Path -Leaf $output)" -Encoding ASCII
Write-Output "$output"
