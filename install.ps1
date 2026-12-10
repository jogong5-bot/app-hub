# 자동 모으기 예약(1시간마다). 끄기: Unregister-ScheduledTask AppHubCollect -Confirm:$false
$py = (Get-Command python).Source -replace 'python\.exe$', 'pythonw.exe'
$act = New-ScheduledTaskAction -Execute $py -Argument "-I `"$PSScriptRoot\collect.py`"" -WorkingDirectory $PSScriptRoot
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date).Date.AddMinutes(23) -RepetitionInterval (New-TimeSpan -Hours 1)
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -AllowStartIfOnBatteries
Register-ScheduledTask AppHubCollect -Action $act -Trigger $trg -Settings $set -Force | Out-Null
