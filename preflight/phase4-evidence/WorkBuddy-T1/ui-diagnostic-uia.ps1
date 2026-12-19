$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$session=(Get-CimInstance Win32_Process -Filter ("ProcessId="+$PID)).SessionId
$root=[System.Windows.Automation.AutomationElement]::FromHandle([IntPtr]1639490)
$condition=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::IsControlElementProperty,$true)
$elements=$root.FindAll([System.Windows.Automation.TreeScope]::Descendants,$condition)
$rows=@()
foreach($element in $elements){try{$current=$element.Current;$type=$current.ControlType.ProgrammaticName;if($type -match 'Button|Edit|ComboBox|TabItem|Document|MenuItem|ListItem'){$r=$current.BoundingRectangle;$rows+=[pscustomobject]@{type=$type;name=$current.Name;automation_id=$current.AutomationId;enabled=$current.IsEnabled;left=[int]$r.Left;top=[int]$r.Top;width=[int]$r.Width;height=[int]$r.Height}}}catch{}}
@{session_id=$session;hwnd=1639490;elements=$rows} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath 'C:\eval\phase4-diagnostics-20261215\workbuddy-uia.json' -Encoding UTF8
