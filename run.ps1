$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$envFile = Join-Path $PSScriptRoot ".env"
$hasEnvKey = [bool]$env:GEMINI_API_KEY -or [bool]$env:GOOGLE_API_KEY

if (-not $hasEnvKey -and (Test-Path $envFile)) {
    $envContent = Get-Content $envFile -Raw
    if ($envContent -match 'GEMINI_API_KEY\s*=\s*"?your-api-key"?') {
        Write-Error "Please replace 'your-api-key' in .env (or set `$env:GEMINI_API_KEY) before running."
        exit 1
    }
    uv run --env-file .env python stockpricewatch.py @args
} elseif ($hasEnvKey) {
    uv run python stockpricewatch.py @args
} else {
    Write-Error "Set GEMINI_API_KEY in .env or `$env:GEMINI_API_KEY before running."
    exit 1
}
exit $LASTEXITCODE
