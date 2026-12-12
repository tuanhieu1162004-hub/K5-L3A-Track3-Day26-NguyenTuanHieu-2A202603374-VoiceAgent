param(
    [ValidateSet('baseline', 'patient', 'concise')]
    [string]$Profile = 'baseline',
    [ValidateRange(1024, 65535)]
    [int]$Port = 7860
)

$ErrorActionPreference = 'Stop'
$projectDir = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $projectDir '.venv\Scripts\python.exe'
$profilePath = Join-Path $projectDir "profiles\$Profile.env.example"
if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw 'Create .venv and install the project first (see README.md).'
}

# Restore shell settings when the voice session ends, including on Ctrl+C.
$previousValues = @{}
$previousValues['AGENT_TEST_PROFILE'] = [Environment]::GetEnvironmentVariable('AGENT_TEST_PROFILE', 'Process')
try {
    [Environment]::SetEnvironmentVariable('AGENT_TEST_PROFILE', $Profile, 'Process')
    foreach ($line in Get-Content -LiteralPath $profilePath -Encoding UTF8) {
        if ($line -match '^([A-Z_]+)=(.*)$') {
            $name = $Matches[1]
            $value = $Matches[2]
            $previousValues[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
            [Environment]::SetEnvironmentVariable($name, $value, 'Process')
        }
    }
    & $pythonPath -m voice_agent.cli run --port $Port
    $runExitCode = $LASTEXITCODE
}
finally {
    foreach ($name in $previousValues.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previousValues[$name], 'Process')
    }
}
exit $runExitCode
