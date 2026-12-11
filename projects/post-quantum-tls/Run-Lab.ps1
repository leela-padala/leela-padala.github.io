[CmdletBinding()]
param(
    [switch]$IncludeOqs,
    [string]$SourcePath
)

$ErrorActionPreference = 'Stop'
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Install and start Docker Desktop with Linux containers, then run this script again.'
}

$dockerOs = docker info --format '{{.OSType}}' 2>$null
if ($LASTEXITCODE -ne 0 -or $dockerOs -ne 'linux') {
    throw 'Start Docker Desktop and switch to Linux containers, then try again.'
}

$sourceMount = @()
$sourceArgs = @()
if ($SourcePath) {
    $sourceDirectory = Get-Item -LiteralPath $SourcePath
    if (-not ($sourceDirectory -is [IO.DirectoryInfo])) {
        throw 'SourcePath must point to a local directory.'
    }
    $sourceMount = @('--volume', "$($sourceDirectory.FullName):/source:ro")
    $sourceArgs = @('--source', '/source')
}

$runName = (Get-Date).ToUniversalTime().ToString('yyyyMMdd-HHmmssZ') + '-' + [Guid]::NewGuid().ToString('N').Substring(0, 8)
$resultPath = Join-Path (Join-Path $PSScriptRoot 'results') $runName
$isolatedRun = @('--rm', '--network', 'none', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges')
$imageIdFile = Join-Path ([IO.Path]::GetTempPath()) ('leela-pqc-image-' + [Guid]::NewGuid().ToString('N'))

try {
    docker build --target core --iidfile $imageIdFile $PSScriptRoot
    if ($LASTEXITCODE -ne 0) { throw 'The TLS lab image could not be built.' }
    $imageId = (Get-Content -Raw -LiteralPath $imageIdFile).Trim()
    New-Item -ItemType Directory -Path $resultPath | Out-Null
    Write-Host "Saving evidence in $resultPath"
    docker run @isolatedRun --volume "$($resultPath):/results" @sourceMount $imageId @sourceArgs
    $coreExit = $LASTEXITCODE

    if ($IncludeOqs) {
        Remove-Item -LiteralPath $imageIdFile
        docker build --target oqs --iidfile $imageIdFile $PSScriptRoot
        if ($LASTEXITCODE -ne 0) { throw "The OQS image build failed. The core evidence is in $resultPath." }
        $imageId = (Get-Content -Raw -LiteralPath $imageIdFile).Trim()
        $oqsOutput = @(docker run @isolatedRun $imageId)
        $oqsExit = $LASTEXITCODE
        $oqsReport = Join-Path $resultPath 'oqs-results.txt'
        [IO.File]::WriteAllLines($oqsReport, [string[]]$oqsOutput, [Text.UTF8Encoding]::new($false))
        $oqsOutput | Write-Host
        if ($oqsExit -ne 0) { throw "The OQS demo failed. See $resultPath." }
    }

    if ($coreExit -ne 0) { throw "The core run exited with code $coreExit. See $resultPath." }
    Write-Host "Open $(Join-Path $resultPath 'TLS_REPORT.md')"
}
finally {
    if (Test-Path -LiteralPath $imageIdFile) {
        Remove-Item -LiteralPath $imageIdFile
    }
}
