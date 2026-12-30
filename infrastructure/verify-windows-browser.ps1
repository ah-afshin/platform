param(
    [Parameter(Mandatory)][string]$Project,
    [int]$WebPort = 3023,
    [int]$ApiPort = 8023,
    [string]$Distribution = 'Ubuntu-24.04',
    [switch]$AllowSynthetic
)

$ErrorActionPreference = 'Stop'
if (-not $AllowSynthetic) { throw 'Use -AllowSynthetic only for a dedicated, unseeded disposable project.' }
$repoRoot = Split-Path $PSScriptRoot -Parent
$runnerRoot = Join-Path $repoRoot '.verification/browser-windows'
$screenRoot = Join-Path $repoRoot '.verification/screenshots'
$sourceRoot = Join-Path $repoRoot 'apps/web'
$linuxPathOutput = & wsl -d $Distribution -u root -- wslpath -a ($repoRoot -replace '\\', '/')
if ($LASTEXITCODE -ne 0) { throw 'Could not resolve the WSL repository path.' }
$linuxRoot = $linuxPathOutput.Trim()

function Linux {
    & wsl -d $Distribution -u root --cd $linuxRoot -- env "WEB_PORT=$WebPort" "API_PORT=$ApiPort" @args
    if ($LASTEXITCODE -ne 0) { throw "WSL command failed: $args" }
}
function Browser([string]$Spec) {
    & pnpm exec playwright test "tests/$Spec.spec.ts"
    if ($LASTEXITCODE -ne 0) { throw "Browser phase failed: $Spec" }
}
function Health([int]$Expected) {
    $live = Invoke-WebRequest "http://127.0.0.1:$ApiPort/health/live" -SkipHttpErrorCheck
    $ready = Invoke-WebRequest "http://127.0.0.1:$ApiPort/health/ready" -SkipHttpErrorCheck
    if ($live.StatusCode -ne 200 -or $ready.StatusCode -ne $Expected) { throw 'Health status mismatch.' }
    $body = $ready.Content | ConvertFrom-Json
    if ($Expected -eq 503 -and $body.code -ne 'database_unavailable') { throw 'Outage code mismatch.' }
    if ($Expected -eq 200 -and $body.status -ne 'ready') { throw 'Readiness payload mismatch.' }
    Write-Output "API live=200 ready=$Expected"
}

New-Item -ItemType Directory -Force (Join-Path $runnerRoot 'tests'), $screenRoot | Out-Null
$webPackage = Get-Content (Join-Path $sourceRoot 'package.json') -Raw | ConvertFrom-Json
$package = @{ private = $true; packageManager = $webPackage.packageManager; devDependencies = @{'@playwright/test' = $webPackage.devDependencies.'@playwright/test'} }
$package | ConvertTo-Json | Set-Content (Join-Path $runnerRoot 'package.json') -Encoding utf8NoBOM
Copy-Item (Join-Path $sourceRoot 'playwright.config.ts') $runnerRoot
Copy-Item (Join-Path $sourceRoot 'tests/*.spec.ts') (Join-Path $runnerRoot 'tests')
$names = 'PLAYWRIGHT_CHANNEL', 'PLAYWRIGHT_BASE_URL', 'CATALOG_EXPECT', 'PLAYWRIGHT_EXPECT', 'CATALOG_SCREENSHOT_DIR'
$saved = @{}
foreach ($name in $names) { $saved[$name] = [Environment]::GetEnvironmentVariable($name, 'Process') }
$apiStopped = $false
$dbStopped = $false
Push-Location $runnerRoot
try {
    & pnpm install --ignore-scripts
    if ($LASTEXITCODE -ne 0) { throw 'Pinned browser runner installation failed.' }
    $env:PLAYWRIGHT_CHANNEL = 'msedge'
    $env:PLAYWRIGHT_BASE_URL = "http://127.0.0.1:$WebPort"
    $env:CATALOG_SCREENSHOT_DIR = $screenRoot
    Linux docker compose -p $Project up -d --wait db api web
    $env:CATALOG_EXPECT = 'empty'
    Browser catalog
    Linux docker compose -p $Project exec -T api uv run --no-sync python manage.py seed_catalog
    $env:CATALOG_EXPECT = 'ready'
    Browser catalog
    Get-Content (Join-Path $repoRoot 'infrastructure/catalog-refresh.py') -Raw | & wsl -d $Distribution -u root --cd $linuxRoot -- docker compose -p $Project exec -T -e CATALOG_TEST_ALLOW_SYNTHETIC=1 api uv run --no-sync python manage.py shell
    if ($LASTEXITCODE -ne 0) { throw 'Fresh-request probe failed.' }
    $apiStopped = $true
    Linux docker compose -p $Project stop api
    $env:CATALOG_EXPECT = 'unavailable'
    Browser catalog
    Linux docker compose -p $Project up -d --wait api
    $apiStopped = $false
    $env:CATALOG_EXPECT = 'ready'
    Browser catalog
    $env:PLAYWRIGHT_EXPECT = 'ready'
    Health 200
    Browser status
    $dbStopped = $true
    Linux docker compose -p $Project stop db
    Health 503
    $env:PLAYWRIGHT_EXPECT = 'database'
    Browser status
    Linux docker compose -p $Project up -d --wait db
    $dbStopped = $false
    Health 200
    $env:PLAYWRIGHT_EXPECT = 'ready'
    Browser status
} finally {
    $recoveryFailed = $false
    if ($apiStopped) {
        try { Linux docker compose -p $Project up -d --wait api } catch { Write-Warning $_; $recoveryFailed = $true }
    }
    if ($dbStopped) {
        try { Linux docker compose -p $Project up -d --wait db } catch { Write-Warning $_; $recoveryFailed = $true }
    }
    foreach ($name in $names) { [Environment]::SetEnvironmentVariable($name, $saved[$name], 'Process') }
    Pop-Location
    if ($recoveryFailed) { throw 'Test service recovery failed; inspect this project before continuing.' }
}
