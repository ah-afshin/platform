param(
    [Parameter(Mandatory)][ValidatePattern('^plt003-[a-z0-9-]+$')][string]$Project,
    [string]$Distribution = 'Ubuntu-24.04',
    [switch]$AllowSynthetic
)
$ErrorActionPreference = 'Stop'
if (-not $AllowSynthetic) { throw 'Requires an isolated synthetic PLT-003 stack on 3033/8033.' }
$repoRoot = Split-Path $PSScriptRoot -Parent
$runner = Join-Path $repoRoot '.verification/browser-windows'
$source = Join-Path $repoRoot 'apps/web'
New-Item -ItemType Directory -Force (Join-Path $runner 'tests') | Out-Null
$manifest = Get-Content (Join-Path $source 'package.json') -Raw | ConvertFrom-Json
$installed = Join-Path $runner 'node_modules/@playwright/test/package.json'
if (-not (Test-Path $installed) -or (Get-Content $installed -Raw | ConvertFrom-Json).version -ne $manifest.devDependencies.'@playwright/test') {
    @{private=$true; packageManager=$manifest.packageManager; devDependencies=@{'@playwright/test'=$manifest.devDependencies.'@playwright/test'}} | ConvertTo-Json | Set-Content (Join-Path $runner 'package.json') -Encoding utf8NoBOM
    Push-Location $runner
    try { & pnpm install --ignore-scripts; if ($LASTEXITCODE -ne 0) {throw 'Browser runner installation failed'} }
    finally { Pop-Location }
}
Copy-Item (Join-Path $source 'tests/identity.spec.ts') (Join-Path $runner 'tests/identity.spec.ts')
Copy-Item (Join-Path $source 'playwright.identity.config.ts') $runner
$names = 'IDENTITY_TEST_STAFF_PASSWORD', 'IDENTITY_TEST_OFFERING_A', 'IDENTITY_TEST_OFFERING_B', 'PLAYWRIGHT_CHANNEL'
$saved = @{}
foreach ($name in $names) { $saved[$name] = [Environment]::GetEnvironmentVariable($name, 'Process') }
try {
    $password = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
    $payload = @{password=$password} | ConvertTo-Json -Compress
    $result = $payload | & wsl -d $Distribution -u root -- docker exec -i "$Project-api-1" /app/.venv/bin/python -c 'import json,os,sys; os.environ.setdefault("DJANGO_SETTINGS_MODULE","config.settings"); import django; django.setup(); os.environ["IDENTITY_ACCEPTANCE"]="1"; os.environ["IDENTITY_TEST_STAFF_PASSWORD"]=json.load(sys.stdin)["password"]; from django.core.management import call_command; call_command("seed_identity_acceptance")'
    if ($LASTEXITCODE -ne 0) { throw 'Synthetic fixture setup failed' }
    $fixture = $result | ConvertFrom-Json
    $env:IDENTITY_TEST_STAFF_PASSWORD = $password
    $env:IDENTITY_TEST_OFFERING_A = $fixture.offering_a
    $env:IDENTITY_TEST_OFFERING_B = $fixture.offering_b
    $env:PLAYWRIGHT_CHANNEL = 'msedge'
    Push-Location $runner
    try {
        & node node_modules/@playwright/test/cli.js test --config playwright.identity.config.ts
        if ($LASTEXITCODE -ne 0) { throw 'Real identity acceptance failed; see sanitized stage above' }
    } finally { Pop-Location }
} finally {
    foreach ($name in $names) { [Environment]::SetEnvironmentVariable($name, $saved[$name], 'Process') }
}
