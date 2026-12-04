param([switch]$SkipBuild, [switch]$ResetV1)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $repoRoot
$statePath = Join-Path $repoRoot '.local/progressive'
New-Item -ItemType Directory -Force -Path $statePath | Out-Null
$contextName = 'kind-sarseg-spinnaker'
function Run-Checked([string]$Executable, [string[]]$Arguments) {
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Fallo: $Executable $($Arguments -join ' ')" }
}
Run-Checked 'docker' @('info', '--format', '{{.ServerVersion}}')
Run-Checked 'kubectl' @('--context', $contextName, 'get', 'nodes', '--request-timeout=15s')
$versions = Get-Content progressive/versions.json -Raw | ConvertFrom-Json
foreach ($download in $versions.downloads) {
    $targetPath = Join-Path $statePath $download.file
    if (-not (Test-Path -LiteralPath $targetPath)) {
        Invoke-WebRequest -Uri $download.url -OutFile $targetPath
    }
    if ((Get-FileHash -LiteralPath $targetPath -Algorithm SHA256).Hash.ToLower() -ne $download.sha256) {
        throw "La huella del archivo no coincide: $($download.file)"
    }
}
Run-Checked 'kubectl' @('--context', $contextName, 'apply', '-f', 'progressive/platform/namespace.yml')
Run-Checked 'kubectl' @('--context', $contextName, 'apply', '--server-side', '-n', 'argo-rollouts', '-f', "$statePath/argo-install.yaml")
Run-Checked 'kubectl' @('--context', $contextName, 'apply', '--server-side', '-f', "$statePath/traefik-crds.yaml")
Run-Checked 'kubectl' @('--context', $contextName, 'apply', '-f', 'progressive/platform/traefik.yml')
if (-not $SkipBuild) {
    Run-Checked 'docker' @('image', 'inspect', 'sarseg-web:9984bc57', '--format', '{{.Id}}')
    foreach ($release in @('v1', 'v2')) {
        Run-Checked 'docker' @('build', '-t', "sarseg-progressive:$release", '--build-arg', "RELEASE=$release", 'progressive/image')
    }
    Run-Checked 'docker' @('build', '-t', 'sarseg-progressive:v2-fallo-http503', '--build-arg', 'RELEASE=v2-fallo', '--build-arg', 'FAULT=true', 'progressive/image')
}
Run-Checked '.tools/kind.exe' @('load', 'docker-image', 'sarseg-progressive:v1', 'sarseg-progressive:v2', 'sarseg-progressive:v2-fallo-http503', '--name', 'sarseg-spinnaker')
Run-Checked 'kubectl' @('--context', $contextName, 'apply', '-f', 'progressive/k8s/services-routing.yml')
foreach ($strategy in @('canary', 'bluegreen')) {
    & kubectl --context $contextName -n sarseg-rollouts get rollout "sarseg-$strategy" *> $null
    if ($LASTEXITCODE -ne 0 -or $ResetV1) {
        Run-Checked 'kubectl' @('--context', $contextName, 'apply', '-f', "progressive/k8s/$strategy-rollout.yml")
    }
}
Run-Checked 'kubectl' @('--context', $contextName, '-n', 'argo-rollouts', 'rollout', 'status', 'deployment/argo-rollouts', '--timeout=180s')
Run-Checked 'kubectl' @('--context', $contextName, '-n', 'sarseg-rollouts', 'rollout', 'status', 'deployment/traefik', '--timeout=180s')
foreach ($fileName in @('dashboard.pid', 'traefik-forward.pid')) {
    $pidPath = Join-Path $statePath $fileName
    if (Test-Path -LiteralPath $pidPath) {
        $ownedProcessId = [int](Get-Content -LiteralPath $pidPath)
        $ownedProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $ownedProcessId"
        if ($ownedProcess -and $ownedProcess.CommandLine -like '*sarseg-rollouts*' -and $ownedProcess.Name -like '*kubectl*') {
            Stop-Process -Id $ownedProcessId
        }
    }
}
$rolloutsExe = Join-Path $statePath 'kubectl-argo-rollouts.exe'
$dashboardProcess = Start-Process $rolloutsExe -ArgumentList @('--context', $contextName, '-n', 'sarseg-rollouts', 'dashboard', '--port', '15000', '--address', '127.0.0.1') -WindowStyle Hidden -PassThru -RedirectStandardOutput "$statePath/dashboard.log" -RedirectStandardError "$statePath/dashboard-error.log"
$dashboardProcess.Id | Set-Content "$statePath/dashboard.pid"
$routerPods = kubectl --context $contextName -n sarseg-rollouts get pods -l app=sarseg-traefik -o json | ConvertFrom-Json
$routerPodName = @($routerPods.items | Where-Object { -not $_.metadata.deletionTimestamp -and $_.status.phase -eq 'Running' } | Sort-Object { $_.metadata.creationTimestamp } -Descending)[0].metadata.name
if (-not $routerPodName) { throw 'No se encontró un Pod de Traefik listo.' }
$forwardProcess = Start-Process kubectl -ArgumentList @('--context', $contextName, '-n', 'sarseg-rollouts', 'port-forward', "pod/$routerPodName", '15080:8000', '15081:8001', '15082:8002', '15090:9000', '--address', '127.0.0.1') -WindowStyle Hidden -PassThru -RedirectStandardOutput "$statePath/traefik-forward.log" -RedirectStandardError "$statePath/traefik-forward-error.log"
$forwardProcess.Id | Set-Content "$statePath/traefik-forward.pid"
Write-Output 'Argo Rollouts: http://127.0.0.1:15000/rollouts'
Write-Output 'Canary: 15080; BlueGreen activo: 15081; preview: 15082; Traefik: http://127.0.0.1:15090/dashboard/'
Write-Output 'Los cambios de versiones y promociones se realizan con Operate-Release.ps1 o desde el dashboard.'
