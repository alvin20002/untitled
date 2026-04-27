$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = 'C:\Users\hp\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
$cmd = 'C:\Windows\System32\cmd.exe'

function Start-HiddenCommand {
    param(
        [string]$CommandLine,
        [string]$PidFile
    )

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $cmd
    $psi.Arguments = "/c `"$CommandLine`""
    $psi.WorkingDirectory = $root
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $process = [System.Diagnostics.Process]::Start($psi)
    Set-Content -Path (Join-Path $root $PidFile) -Value $process.Id
    return $process.Id
}

foreach ($logName in @("backend-local.log", "backend-local.err.log", "frontend-local.log", "frontend-local.err.log")) {
    $logPath = Join-Path $root $logName
    if (Test-Path $logPath) {
        Remove-Item $logPath -Force
    }
}

$backendCommand = "`"$python`" backend\scripts\run_local_backend.py 1>>backend-local.log 2>>backend-local.err.log"
$frontendCommand = "`"$python`" -m http.server 8080 --bind 127.0.0.1 --directory frontend 1>>frontend-local.log 2>>frontend-local.err.log"

$backendPid = Start-HiddenCommand -CommandLine $backendCommand -PidFile "backend-local.pid"
$frontendPid = Start-HiddenCommand -CommandLine $frontendCommand -PidFile "frontend-local.pid"

Write-Output "backend_pid=$backendPid"
Write-Output "frontend_pid=$frontendPid"
