param(
    [Parameter(Mandatory = $true)]
    [string] $OutputPath,
    [switch] $RequestRendererAccessibility
)

$ErrorActionPreference = 'Stop'

function Get-SafeAutomationId([string] $Value) {
    if (-not $Value) { return $null }
    if ($Value -match '^(local_|[0-9a-fA-F-]{24,}$)' -or $Value.Length -gt 64) { return '[omitted]' }
    if ($Value -match '^[A-Za-z0-9_.:-]+$') { return $Value }
    return '[omitted]'
}

function Get-SafeName([string] $Value) {
    $allowed = @(
        '豆包工作', '新建任务', '工作区', '选择工作区', '工作台', '发送', '停止',
        '继续', '提交', '上传', '附件', '文件', '选择文件夹', '任务输入',
        '新工作任务', '本地电脑', '项目', '新建项目', '按需确认', '刚刚', '取消'
    )
    if ($Value -and $allowed -contains $Value.Trim()) { return $Value.Trim() }
    return $null
}

$result = [ordered]@{
    schema = 'doubao-ui-discovery-v1'
    observed_utc = [DateTime]::UtcNow.ToString('o')
    probe_mode = 'read-only; no text values, message bodies, or screenshots captured'
    request_renderer_accessibility = [bool] $RequestRendererAccessibility
    candidate_windows = @()
    top_level_process_names = @()
    error = $null
}

try {
    Add-Type -AssemblyName UIAutomationClient
    Add-Type -AssemblyName UIAutomationTypes

    if ($RequestRendererAccessibility) {
        Add-Type -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

public static class DoubaoAccessibleNative {
    private delegate bool EnumWindow(IntPtr window, IntPtr state);
    [DllImport("user32.dll")] private static extern bool EnumChildWindows(IntPtr window, EnumWindow callback, IntPtr state);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern int GetClassName(IntPtr window, StringBuilder name, int maxCount);
    [DllImport("oleacc.dll")] private static extern int AccessibleObjectFromWindow(IntPtr window, uint objectId, ref Guid interfaceId, out IntPtr accessible);

    public static string[] Request(IntPtr root) {
        var result = new List<string>();
        EnumChildWindows(root, (window, state) => {
            var buffer = new StringBuilder(256);
            GetClassName(window, buffer, buffer.Capacity);
            string name = buffer.ToString();
            if (name.StartsWith("Chrome_RenderWidgetHostHWND", StringComparison.Ordinal)) {
                Guid iidAccessible = new Guid("618736E0-3C3D-11CF-810C-00AA00389B71");
                IntPtr accessible;
                int status = AccessibleObjectFromWindow(window, 0xfffffffc, ref iidAccessible, out accessible);
                if (accessible != IntPtr.Zero) Marshal.Release(accessible);
                result.Add(name + ":MSAA:0x" + status.ToString("x8"));
            } else if (name.Length > 0) {
                result.Add(name);
            }
            return true;
        }, IntPtr.Zero);
        return result.ToArray();
    }
}
'@
    }

    $trueCondition = [System.Windows.Automation.Condition]::TrueCondition
    $children = [System.Windows.Automation.AutomationElement]::RootElement.FindAll(
        [System.Windows.Automation.TreeScope]::Children,
        $trueCondition
    )
    $processNames = @()
    $candidates = @()

    foreach ($window in $children) {
        try {
            $current = $window.Current
            $process = Get-Process -Id $current.ProcessId -ErrorAction Stop
            $processName = $process.ProcessName
            $processNames += $processName
            $isCandidate = ($processName -match '(?i)doubao|saman') -or ($current.Name -match '豆包工作|Doubao Work')
            if (-not $isCandidate) { continue }

            $childWindowDiagnostics = @()
            if ($RequestRendererAccessibility -and $current.NativeWindowHandle) {
                $childWindowDiagnostics = @([DoubaoAccessibleNative]::Request([IntPtr]$current.NativeWindowHandle))
                if ($childWindowDiagnostics -match ':MSAA:0x00000000$') {
                    Start-Sleep -Milliseconds 750
                }
            }

            $elements = $window.FindAll(
                [System.Windows.Automation.TreeScope]::Descendants,
                $trueCondition
            )
            $counts = @{}
            $controls = @()
            $limit = [Math]::Min($elements.Count, 500)
            for ($index = 0; $index -lt $limit; $index++) {
                $element = $elements.Item($index)
                try {
                    $control = $element.Current
                    $typeName = $control.ControlType.ProgrammaticName
                    if (-not $counts.ContainsKey($typeName)) { $counts[$typeName] = 0 }
                    $counts[$typeName]++
                    $patterns = @($element.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName })
                    $controls += [ordered]@{
                        control_type = $typeName
                        automation_id = Get-SafeAutomationId $control.AutomationId
                        class_name = if ($control.ClassName -match '^[A-Za-z0-9_.:-]{1,80}$') { $control.ClassName } else { '[omitted]' }
                        safe_label = Get-SafeName $control.Name
                        enabled = $control.IsEnabled
                        keyboard_focusable = $control.IsKeyboardFocusable
                        offscreen = $control.IsOffscreen
                        supported_pattern_types = $patterns
                    }
                }
                catch {
                    $counts['[element-read-error]'] = 1 + [int]$counts['[element-read-error]']
                }
            }

            $titleClass = if ($current.Name -match '^(豆包工作|Doubao Work)(\s|$)') { 'product-title' } else { 'omitted' }
            $candidates += [ordered]@{
                process_name = $processName
                process_id = $current.ProcessId
                window_class = if ($current.ClassName -match '^[A-Za-z0-9_.:-]{1,80}$') { $current.ClassName } else { '[omitted]' }
                title_class = $titleClass
                native_child_window_diagnostics = $childWindowDiagnostics
                descendant_count = $elements.Count
                returned_control_count = $controls.Count
                truncated = ($elements.Count -gt $limit)
                control_type_counts = $counts
                controls = $controls
            }
        }
        catch {
            continue
        }
    }

    $result.top_level_process_names = @($processNames | Sort-Object -Unique)
    $result.candidate_windows = $candidates
}
catch {
    $result.error = $_.Exception.GetType().FullName
}

$pending = $OutputPath + '.partial'
$parent = Split-Path -Parent $OutputPath
if ($parent -and -not (Test-Path -LiteralPath $parent)) {
    New-Item -ItemType Directory -Path $parent -Force | Out-Null
}
[IO.File]::WriteAllText($pending, ($result | ConvertTo-Json -Depth 12), (New-Object Text.UTF8Encoding($false)))
Move-Item -LiteralPath $pending -Destination $OutputPath -Force
