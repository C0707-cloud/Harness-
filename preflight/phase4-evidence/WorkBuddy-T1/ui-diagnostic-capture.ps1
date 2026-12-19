$ErrorActionPreference='Stop'
trap { [IO.File]::WriteAllText('C:\eval\phase4-diagnostics-20261215\capture-error.txt', ($_ | Out-String)); exit 2 }
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public struct WorkBuddyRect { public int Left; public int Top; public int Right; public int Bottom; }
public static class WorkBuddyWin32 { [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd,int nCmdShow); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd); [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd,out WorkBuddyRect rect); }
"@
$session=(Get-CimInstance Win32_Process -Filter ("ProcessId="+$PID)).SessionId
if($session -ne 1){throw "Expected logged-in Session 1, got $session"}
$app=Get-Process -Name 'WorkBuddy-app' | Where-Object {$_.MainWindowTitle -eq 'WorkBuddy' -and $_.MainWindowHandle -ne 0} | Select-Object -First 1
if(-not $app){throw 'WorkBuddy main window not found'}
$hwnd=[IntPtr]$app.MainWindowHandle
[WorkBuddyWin32]::ShowWindow($hwnd,9) | Out-Null
[WorkBuddyWin32]::SetForegroundWindow($hwnd) | Out-Null
Start-Sleep -Milliseconds 700
$rect=New-Object WorkBuddyRect
if(-not [WorkBuddyWin32]::GetWindowRect($hwnd,[ref]$rect)){throw 'WorkBuddy window bounds unavailable'}
$width=$rect.Right-$rect.Left; $height=$rect.Bottom-$rect.Top
if($width -lt 1 -or $height -lt 1){throw "Invalid bounds ${width}x${height}"}
$bitmap=New-Object System.Drawing.Bitmap($width,$height)
$graphics=[System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($rect.Left,$rect.Top,0,0,$bitmap.Size)
$png='C:\eval\phase4-diagnostics-20261215\workbuddy-window-session1.png'
$bitmap.Save($png,[System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose(); $bitmap.Dispose()
[pscustomobject]@{session_id=$session;pid=$app.Id;hwnd=$app.MainWindowHandle;width=$width;height=$height;png=$png} | ConvertTo-Json -Compress | Set-Content -LiteralPath 'C:\eval\phase4-diagnostics-20261215\workbuddy-window-session1.json' -Encoding ASCII

