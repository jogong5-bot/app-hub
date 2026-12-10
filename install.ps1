# 자동 모으기 예약(1시간마다). 끄기: Unregister-ScheduledTask AppHubCollect -Confirm:$false
$py = (Get-Command python).Source -replace 'python\.exe$', 'pythonw.exe'
$act = New-ScheduledTaskAction -Execute $py -Argument "-I `"$PSScriptRoot\collect.py`"" -WorkingDirectory $PSScriptRoot
$trg = New-ScheduledTaskTrigger -Once -At (Get-Date).Date.AddMinutes(23) -RepetitionInterval (New-TimeSpan -Hours 1)
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -AllowStartIfOnBatteries
Register-ScheduledTask AppHubCollect -Action $act -Trigger $trg -Settings $set -Force | Out-Null

# 집 PC 웹앱 서버(serve.py). 로그인할 때 + 꺼졌으면 10분 안에 다시 켬. 끄기: Unregister-ScheduledTask AppHubServe -Confirm:$false
$act = New-ScheduledTaskAction -Execute $py -Argument "-I `"$PSScriptRoot\serve.py`"" -WorkingDirectory $PSScriptRoot
$trg = @((New-ScheduledTaskTrigger -AtLogOn), (New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 10)))
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -DontStopOnIdleEnd
Register-ScheduledTask AppHubServe -Action $act -Trigger $trg -Settings $set -Force | Out-Null
Start-ScheduledTask AppHubServe
