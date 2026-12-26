# 집 PC에 한 번만 실행: 5분마다 receive.ps1 을 창 없이 돌린다
param([string]$Root = 'D:\바로작업실_고객자료', [Parameter(Mandatory)][string]$Api)
$ErrorActionPreference = 'Stop'
$me = $PSScriptRoot
New-Item -ItemType Directory -Force -Path $Root | Out-Null
$cmd = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File ""' + $me + '\receive.ps1"" -Root ""' + $Root + '"" -Api ""' + $Api + '""'
[IO.File]::WriteAllText("$me\run.vbs", 'CreateObject("WScript.Shell").Run "' + $cmd + '", 0, True', [Text.Encoding]::Unicode)
$a = New-ScheduledTaskAction -Execute 'wscript.exe' -Argument "//B `"$me\run.vbs`""
$t = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 5)
$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 6)
Register-ScheduledTask -TaskName '바로작업실 자료 받기' -Action $a -Trigger $t -Settings $s -Force | Out-Null
Start-ScheduledTask -TaskName '바로작업실 자료 받기'
