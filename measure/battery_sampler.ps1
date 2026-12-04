param([int]$Seconds = 3600, [string]$Out = ("measure\data\battery_" + (Get-Date -Format "yyyyMMddTHHmmss") + ".csv"))
New-Item -ItemType Directory -Force -Path (Split-Path $Out) | Out-Null
"utc,discharge_mw,remaining_mwh,voltage_mv,discharging" | Out-File $Out -Encoding ascii
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
  $b = Get-CimInstance -Namespace root\wmi -ClassName BatteryStatus
  "{0},{1},{2},{3},{4}" -f (Get-Date).ToUniversalTime().ToString("o"), $b.DischargeRate, $b.RemainingCapacity, $b.Voltage, $b.Discharging | Out-File $Out -Append -Encoding ascii
  Start-Sleep -Milliseconds 500
}