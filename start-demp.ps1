$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = (Get-Command python -ErrorAction Stop).Source

Write-Host 'Starting itinerary, budget, and coordinator A2A agents...'
$agents = @(
    @{ Role = 'itinerary'; Port = 9101 },
    @{ Role = 'budget'; Port = 9102 },
    @{ Role = 'coordinator'; Port = 9100 }
)

$processes = foreach ($agent in $agents) {
    Start-Process -FilePath $python -WorkingDirectory $root -ArgumentList @('a2a_demo.py', '--role', $agent.Role, '--port', $agent.Port) -PassThru
}

try {
    Start-Sleep -Seconds 1
    Write-Host "`nSending one A2A task to the coordinator...`n"
    & $python "$root\demo_client.py" 'Plan a 3 day Hyderabad trip for two people with a ₹35,000 budget'
    Write-Host "`nAgent Cards:"
    $agents | ForEach-Object { Write-Host "- http://127.0.0.1:$($_.Port)/.well-known/agent-card.json" }
    Write-Host "`nPress Ctrl+C to stop the demo agents."
    while ($true) { Start-Sleep -Seconds 2 }
}
finally {
    $processes | Stop-Process -Force -ErrorAction SilentlyContinue
}
