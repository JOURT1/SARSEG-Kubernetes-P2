param(
    [Parameter(Mandatory)][ValidateSet('Canary','BlueGreen')][string]$Strategy,
    [Parameter(Mandatory)][ValidateSet('ReleaseV2','Fault','Promote','Abort','Rollback','Status')][string]$Action,
    [int]$Revision = 0
)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
Set-Location $repoRoot
$rolloutsExe = Join-Path $repoRoot '.local/progressive/kubectl-argo-rollouts.exe'
$rolloutName = if ($Strategy -eq 'Canary') {'sarseg-canary'} else {'sarseg-bluegreen'}
$baseArgs = @('--context','kind-sarseg-spinnaker','-n','sarseg-rollouts')
switch ($Action) {
    'ReleaseV2' { & $rolloutsExe @baseArgs set image $rolloutName web=sarseg-progressive:v2 }
    'Fault' { & $rolloutsExe @baseArgs set image $rolloutName web=sarseg-progressive:v2-fallo-http503 }
    'Promote' {
        $rollout = kubectl @baseArgs get rollout $rolloutName -o json | ConvertFrom-Json
        if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar el Rollout.' }
        if ($rollout.status.phase -ne 'Paused') { throw 'El Rollout no está en pausa.' }
        if ($Strategy -eq 'Canary') {
            $step = $rollout.spec.strategy.canary.steps[$rollout.status.currentStepIndex]
            if ($step.pause.duration) { throw 'Espere los 60 segundos de observación antes de aprobar la pausa manual.' }
        }
        & $rolloutsExe @baseArgs promote $rolloutName
    }
    'Abort' { & $rolloutsExe @baseArgs abort $rolloutName }
    'Rollback' {
        if ($Revision -lt 1) { throw 'Indique -Revision con una revisión conocida y validada del dashboard.' }
        & $rolloutsExe @baseArgs undo $rolloutName "--to-revision=$Revision"
    }
    'Status' { & $rolloutsExe @baseArgs get rollout $rolloutName }
}
if ($LASTEXITCODE -ne 0) { throw "La operación $Action no terminó correctamente." }
