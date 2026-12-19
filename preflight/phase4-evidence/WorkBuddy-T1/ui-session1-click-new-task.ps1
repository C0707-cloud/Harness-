$ErrorActionPreference='Stop'
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class WorkBuddyMouse { [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(uint flags,uint dx,uint dy,uint data,UIntPtr extra); }
"@
$session=(Get-CimInstance Win32_Process -Filter ("ProcessId="+$PID)).SessionId
if($session -ne 1){throw "Expected session 1; got $session"}
[WorkBuddyMouse]::SetCursorPos(90,120) | Out-Null
[WorkBuddyMouse]::mouse_event(0x0002,0,0,0,[UIntPtr]::Zero)
Start-Sleep -Milliseconds 80
[WorkBuddyMouse]::mouse_event(0x0004,0,0,0,[UIntPtr]::Zero)
Start-Sleep -Seconds 2
"clicked_new_task x=90 y=120 session=$session"
