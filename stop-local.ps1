$root = Split-Path -Parent $MyInvocation.MyCommand.Path

foreach ($pidFile in @("backend-local.pid", "frontend-local.pid")) {
    $path = Join-Path $root $pidFile
    if (Test-Path $path) {
        $processIdValue = Get-Content $path | Select-Object -First 1
        if ($processIdValue) {
            Stop-Process -Id ([int]$processIdValue) -ErrorAction SilentlyContinue
        }
        Remove-Item $path -ErrorAction SilentlyContinue
    }
}

Write-Output "Stopped local FlowForge processes if they were running."
