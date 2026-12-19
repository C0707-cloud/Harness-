$ErrorActionPreference='Stop'
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public struct WBPoint { public int X; public int Y; }
public struct WBRect { public int Left; public int Top; public int Right; public int Bottom; }
public static class WBInput { [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern bool GetCursorPos(out WBPoint p); [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(WBPoint p); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd,out WBRect r); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd); [DllImport("user32.dll")] public static extern void mouse_event(uint flags,uint dx,uint dy,uint data,UIntPtr extra); }
"@
$session=(Get-CimInstance Win32_Process -Filter ("ProcessId="+$PID)).SessionId
$app=Get-Process -Name 'WorkBuddy-app' | Where-Object {$_.MainWindowTitle -eq 'WorkBuddy' -and $_.MainWindowHandle -ne 0} | Select-Object -First 1
$hwnd=[IntPtr]$app.MainWindowHandle
[WBInput]::SetForegroundWindow($hwnd) | Out-Null
$r=New-Object WBRect; [WBInput]::GetWindowRect($hwnd,[ref]$r) | Out-Null
$x=$r.Left+80; $y=$r.Top+120
[WBInput]::SetCursorPos($x,$y) | Out-Null
$p=New-Object WBPoint; [WBInput]::GetCursorPos([ref]$p) | Out-Null
$under=[WBInput]::WindowFromPoint($p)
[WBInput]::mouse_event(0x0002,0,0,0,[UIntPtr]::Zero); Start-Sleep -Milliseconds 120; [WBInput]::mouse_event(0x0004,0,0,0,[UIntPtr]::Zero)
Start-Sleep -Seconds 2
[pscustomobject]@{session_id=$session;window=$hwnd.ToInt64();left=$r.Left;top=$r.Top;right=$r.Right;bottom=$r.Bottom;click_x=$x;click_y=$y;cursor_x=$p.X;cursor_y=$p.Y;window_under_cursor=$under.ToInt64();foreground=[WBInput]::GetForegroundWindow().ToInt64()} | ConvertTo-Json -Compress | Set-Content -LiteralPath 'C:\eval\phase4-diagnostics-20261215\click-new-task-debug.json' -Encoding ASCII
