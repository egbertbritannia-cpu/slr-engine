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
$paths = @("src", ".streamlit/config.toml", "scripts/setup.ps1", "scripts/start.ps1", "scripts/package.ps1", "README.md", "pyproject.toml", "requirements.lock",
           "docs/guides/windows-install.md", "docs/architecture/repository-structure.md",
           "docs/architecture/SLR_Multi_Agent_Architecture.md", "references/coursework/week6_full.html",
           "references/coursework/week7_full.html", "references/coursework/week7_full_content.md", "docs/superpowers/specs/2026-12-04-slr-engine-mvp-design.md",
           "docs/superpowers/specs/2026-12-04-litlens-slr-ai-design.md",
           "docs/maintenance/2026-12-05-refactor.md", "docs/maintenance/2026-12-05-repository-reorganization.md",
           "docs/acceptance/2026-12-05-ai11-acceptance.md",
           "docs/acceptance/2026-12-05-real-rq-pilot.md",
           "docs/acceptance/2026-12-05-official-prototype-integration.md",
           "docs/acceptance/2026-12-05-official-prototype-review.md",
           "docs/superpowers/specs/2026-12-05-official-prototype-integration-design.md",
           "docs/superpowers/plans/2026-12-05-official-prototype-integration.md")
$zip = [System.IO.Compression.ZipFile]::Open($output, [System.IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($relative in $paths) {
        $path = Join-Path $projectRoot $relative
        if (-not (Test-Path -LiteralPath $path)) { throw "Thiếu file hoặc thư mục $relative." }
        $item = Get-Item -LiteralPath $path
        $files = if ($item.PSIsContainer) { Get-ChildItem -LiteralPath $path -File -Recurse } else { @($item) }
        foreach ($file in $files) {
            if ($file.FullName -match '[\\/]__pycache__[\\/]' -or $file.Extension -eq ".pyc") { continue }
            $isFontNotice = $file.FullName -eq (Join-Path $projectRoot "src/slr_engine/ui/mac/fonts/FONT-NOTICE.txt")
            if ($relative -eq "src" -and $file.Extension -notin @(".py", ".css", ".ttf") -and -not $isFontNotice) { continue }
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
