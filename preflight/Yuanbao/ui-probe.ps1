param(
    [Parameter(Mandatory = $true)] [string] $OutputPath,
    [ValidateSet('Inspect', 'ExpandMode', 'ExpandAttach', 'SelectExpert', 'Activate')] [string] $Action = 'Inspect'
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Add-Type -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

public static class YuanbaoRendererAccess {
    private delegate bool EnumChild(IntPtr window, IntPtr state);
    [DllImport("user32.dll")] private static extern bool EnumChildWindows(IntPtr window, EnumChild callback, IntPtr state);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern int GetClassName(IntPtr window, StringBuilder name, int maxCount);
    [DllImport("oleacc.dll")] private static extern int AccessibleObjectFromWindow(IntPtr window, uint objectId, ref Guid iid, out IntPtr accessible);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr window, int command);
    [DllImport("user32.dll")] private static extern bool BringWindowToTop(IntPtr window);
    [DllImport("user32.dll")] private static extern IntPtr SetFocus(IntPtr window);
    [DllImport("user32.dll")] private static extern uint GetWindowThreadProcessId(IntPtr window, IntPtr process);
    [DllImport("kernel32.dll")] private static extern uint GetCurrentThreadId();
    [DllImport("user32.dll")] private static extern bool AttachThreadInput(uint source, uint target, bool attach);

    public static bool Activate(IntPtr window) {
        uint currentThread = GetCurrentThreadId();
        IntPtr foreground = GetForegroundWindow();
        uint foregroundThread = foreground == IntPtr.Zero ? 0 : GetWindowThreadProcessId(foreground, IntPtr.Zero);
        uint targetThread = GetWindowThreadProcessId(window, IntPtr.Zero);
        bool attachedForeground = foregroundThread != 0 && foregroundThread != currentThread && AttachThreadInput(currentThread, foregroundThread, true);
        bool attachedTarget = targetThread != 0 && targetThread != currentThread && targetThread != foregroundThread && AttachThreadInput(currentThread, targetThread, true);
        try {
            ShowWindow(window, 9);
            BringWindowToTop(window);
            SetForegroundWindow(window);
            SetFocus(window);
            return GetForegroundWindow() == window;
        } finally {
            if (attachedTarget) AttachThreadInput(currentThread, targetThread, false);
            if (attachedForeground) AttachThreadInput(currentThread, foregroundThread, false);
        }
    }

    public static string[] Request(IntPtr root) {
        var result = new List<string>();
        EnumChildWindows(root, (window, state) => {
            var name = new StringBuilder(256);
            GetClassName(window, name, name.Capacity);
            if (!name.ToString().StartsWith("Chrome_RenderWidgetHostHWND", StringComparison.Ordinal)) return true;
            var iid = new Guid("618736E0-3C3D-11CF-810C-00AA00389B71");
            IntPtr accessible;
            int status = AccessibleObjectFromWindow(window, 0xfffffffc, ref iid, out accessible);
            if (accessible != IntPtr.Zero) Marshal.Release(accessible);
            result.Add("MSAA:0x" + status.ToString("x8"));
            return true;
        }, IntPtr.Zero);
        return result.ToArray();
    }
}
'@

$result = [ordered]@{
    schema = 'yuanbao-uia-probe-v1'
    observed_utc = [DateTime]::UtcNow.ToString('o')
    probe_mode = 'read-only; no message text or screenshots captured'
    stage = 'startup'
    candidates = @()
    error = $null
    error_message = $null
}

$parent = Split-Path -Parent $OutputPath
if ($parent -and -not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
$progressPath = $OutputPath + '.progress'
$pending = $progressPath + '.partial'
function Save-Probe {
    [IO.File]::WriteAllText($pending, ($result | ConvertTo-Json -Depth 10), (New-Object Text.UTF8Encoding($false)))
    Move-Item -LiteralPath $pending -Destination $progressPath -Force
}
Save-Probe

try {
    $result.stage = 'load_uia'
    Save-Probe
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $children = [System.Windows.Automation.TreeScope]::Children
    $descendants = [System.Windows.Automation.TreeScope]::Descendants
    $trueCondition = [System.Windows.Automation.Condition]::TrueCondition
    $controlType = [System.Windows.Automation.ControlType]
    $result.stage = 'enumerate_top_level'
    Save-Probe
    $windows = @($root.FindAll($children, $trueCondition))
    $result.stage = 'enumerate_edge_windows'
    Save-Probe
    $candidates = @()
    foreach ($window in $windows) {
        try {
            $current = $window.Current
            $process = Get-Process -Id $current.ProcessId -ErrorAction Stop
            if ($process.ProcessName -ne 'msedge' -or $current.ClassName -ne 'Chrome_WidgetWin_1') { continue }
            $result.stage = 'request_renderer_accessibility'
            Save-Probe
            $renderer = @([YuanbaoRendererAccess]::Request([IntPtr]$current.NativeWindowHandle))
            if ($renderer -match '^MSAA:0x00000000$') { Start-Sleep -Milliseconds 750 }
            $result.stage = 'enumerate_page_controls'
            Save-Probe
            $elements = @($window.FindAll($descendants, $trueCondition))
            $result.stage = 'summarize_page_controls'
            Save-Probe
            $counts = @{}
            $labels = @()
            foreach ($element in $elements) {
                try {
                    $item = $element.Current
                    $type = $item.ControlType.ProgrammaticName
                    if (-not $counts.ContainsKey($type)) { $counts[$type] = 0 }
                    $counts[$type]++
                    $rect = $item.BoundingRectangle
                    if ($item.IsOffscreen -or $rect.X -lt 300 -or $rect.Y -lt 700 -or $rect.Y -gt 1000) { continue }
                    $name = [string]$item.Name
                    if ($type -in @('ControlType.Button','ControlType.Edit','ControlType.Text','ControlType.Group','ControlType.MenuItem')) {
                        $safeName = $null
                        foreach ($token in @('深度思考','专家模式','上传文件','上传','附件','发送','停止','取消','确认','更多','快速回答','AI写作','AI视频','深度研究','PPT生成')) {
                            if ($name.Contains($token)) { $safeName = $token; break }
                        }
                        $safeClassName = $null
                        if ($item.ClassName -match '^[A-Za-z0-9_.:-]{1,80}$') { $safeClassName = $item.ClassName }
                        $safeAutomationId = $null
                        if ($item.AutomationId -match '^[A-Za-z0-9_.:-]{1,64}$') { $safeAutomationId = $item.AutomationId }
                        $labels += [ordered]@{
                            name = $safeName
                            control_type = $type
                            class_name = $safeClassName
                            automation_id = $safeAutomationId
                            enabled = $item.IsEnabled
                            focusable = $item.IsKeyboardFocusable
                            patterns = @($element.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName })
                            bounds = @($rect.X, $rect.Y, $rect.Width, $rect.Height)
                        }
                    }
                } catch { continue }
            }
            $result.stage = 'controls_collected'
            Save-Probe
            $modeChoiceControls = @()
            foreach ($element in $window.FindAll($descendants, $trueCondition)) {
                try {
                    $item = $element.Current
                    $text = [string]$item.Name
                    $safeToken = $null
                    foreach ($token in @('专家模式','深度思考','深度研究','快速回答')) {
                        if ($text.Contains($token)) { $safeToken = $token; break }
                    }
                    if (-not $safeToken) { continue }
                    $safeId = $null
                    if ($item.AutomationId -match '^[A-Za-z0-9_.:-]{1,64}$') { $safeId = $item.AutomationId }
                    $isSelected = $null
                    $selectionPattern = $null
                    if ($element.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$selectionPattern)) {
                        $isSelected = $selectionPattern.Current.IsSelected
                    }
                    $modeChoiceControls += [ordered]@{
                        name = $safeToken
                        control_type = $item.ControlType.ProgrammaticName
                        automation_id = $safeId
                        enabled = $item.IsEnabled
                        focusable = $item.IsKeyboardFocusable
                        selected = $isSelected
                        patterns = @($element.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName })
                        bounds = @($item.BoundingRectangle.X, $item.BoundingRectangle.Y, $item.BoundingRectangle.Width, $item.BoundingRectangle.Height)
                    }
                } catch { continue }
            }
            $titleTag = if ($current.Name -match '(?i)元宝|yuanbao') { 'yuanbao' } else { 'other_edge' }
            $result.stage = 'tag_window'
            Save-Probe
            if ($Action -in @('Activate','ExpandMode','ExpandAttach','SelectExpert') -and $titleTag -eq 'yuanbao') {
                $handle = [IntPtr]$current.NativeWindowHandle
                [void][YuanbaoRendererAccess]::Activate($handle)
                Start-Sleep -Milliseconds 250
                $waitForeground = [Diagnostics.Stopwatch]::StartNew()
                while ([YuanbaoRendererAccess]::GetForegroundWindow() -ne $handle -and $waitForeground.Elapsed.TotalSeconds -lt 5) {
                    [void][YuanbaoRendererAccess]::Activate($handle)
                    Start-Sleep -Milliseconds 100
                }
                if ([YuanbaoRendererAccess]::GetForegroundWindow() -ne $handle) {
                    throw 'Yuanbao window could not be activated'
                }
            }
            $modeOptions = @()
            $modeSelectorCount = $null
            $expert_selected = $false
            $expertMatchCount = $null
            $modeActionError = $null
            if ($Action -in @('ExpandMode','ExpandAttach','SelectExpert') -and $titleTag -eq 'yuanbao') {
                try {
                    $sendAnchor = $null
                    foreach ($element in $elements) {
                        $item = $element.Current
                        if ($item.AutomationId -eq 'yuanbao-send-btn') { $sendAnchor = $item.BoundingRectangle; break }
                    }
                    if ($null -eq $sendAnchor) { throw 'Composer send control anchor not found' }
                    $modeButtons = @()
                    $attachButtons = @()
                    foreach ($element in $elements) {
                        $item = $element.Current
                        $rect = $item.BoundingRectangle
                        $sameRow = [Math]::Abs(($rect.Y + $rect.Height / 2) - ($sendAnchor.Y + $sendAnchor.Height / 2)) -le 4
                        if ($item.ControlType -ne $controlType::Button -or -not $item.IsEnabled -or -not $sameRow) { continue }
                        $pattern = $null
                        if (-not $element.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$pattern)) { continue }
                        if ($rect.Width -ge 88 -and $rect.Width -le 116 -and $rect.X -lt $sendAnchor.X) { $modeButtons += $element }
                        if ($rect.Width -ge 20 -and $rect.Width -le 40 -and $rect.X -lt $sendAnchor.X) { $attachButtons += $element }
                    }
                    $targetButtons = if ($Action -eq 'ExpandAttach') { $attachButtons } else { $modeButtons }
                    $modeSelectorCount = $targetButtons.Count
                    if ($targetButtons.Count -eq 1) {
                        $modePattern = $targetButtons[0].GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern)
                        $openedByProbe = $false
                        if ($modePattern.Current.ExpandCollapseState -eq [System.Windows.Automation.ExpandCollapseState]::Collapsed) {
                            $modePattern.Expand()
                            $openedByProbe = $true
                            Start-Sleep -Milliseconds 300
                        }
                        $expertOptions = @()
                        foreach ($element in $window.FindAll($descendants, $trueCondition)) {
                            try {
                                $option = $element.Current
                                $text = [string]$option.Name
                                $tokens = if ($Action -in @('ExpandMode','SelectExpert')) { @('专家模式','深度思考','快速回答') } else { @('上传文件','本地文件','选择文件','文件','附件','图片') }
                                foreach ($token in $tokens) {
                                    if ($text.Contains($token)) { $modeOptions += $token; break }
                                }
                                if ($Action -eq 'SelectExpert' -and $text.Contains('专家模式') -and $option.IsEnabled -and
                                    $option.ControlType -in @($controlType::Button,$controlType::ListItem,$controlType::MenuItem,$controlType::RadioButton)) {
                                    $expertOptions += $element
                                }
                            } catch { continue }
                        }
                        if ($Action -eq 'SelectExpert') {
                            $expertMatchCount = $expertOptions.Count
                            if ($expertOptions.Count -ne 1) { throw "Expert mode option count: $($expertOptions.Count)" }
                            $selectPattern = $null
                            if ($expertOptions[0].TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$selectPattern)) {
                                $selectPattern.Select()
                            } else {
                                $selectPattern = $null
                                if (-not $expertOptions[0].TryGetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern, [ref]$selectPattern)) {
                                    throw 'Expert mode option is not invokable'
                                }
                                $selectPattern.Invoke()
                            }
                            Start-Sleep -Milliseconds 500
                            # Never trust the pre-action UIA element: Chromium can retain a
                            # stale SelectionItemPattern after the menu closes. Re-open the
                            # selector, re-enumerate controls, and verify the checked option.
                            $freshElements = @($window.FindAll($descendants, $trueCondition))
                            $freshSendAnchor = $null
                            foreach ($element in $freshElements) {
                                $item = $element.Current
                                if ($item.AutomationId -eq 'yuanbao-send-btn') { $freshSendAnchor = $item.BoundingRectangle; break }
                            }
                            if ($null -eq $freshSendAnchor) { throw 'Composer send control anchor lost after selection' }
                            $freshModeButtons = @()
                            foreach ($element in $freshElements) {
                                $item = $element.Current
                                $rect = $item.BoundingRectangle
                                $sameRow = [Math]::Abs(($rect.Y + $rect.Height / 2) - ($freshSendAnchor.Y + $freshSendAnchor.Height / 2)) -le 4
                                if ($item.ControlType -eq $controlType::Button -and $item.IsEnabled -and $sameRow -and
                                    $rect.Width -ge 88 -and $rect.Width -le 116 -and $rect.X -lt $freshSendAnchor.X) {
                                    $pattern = $null
                                    if ($element.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$pattern)) { $freshModeButtons += $element }
                                }
                            }
                            if ($freshModeButtons.Count -ne 1) { throw 'Mode selector could not be re-located after selection' }
                            $freshModePattern = $freshModeButtons[0].GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern)
                            $freshOpenedByProbe = $false
                            if ($freshModePattern.Current.ExpandCollapseState -eq [System.Windows.Automation.ExpandCollapseState]::Collapsed) {
                                $freshModePattern.Expand()
                                $freshOpenedByProbe = $true
                                Start-Sleep -Milliseconds 350
                            }
                            $freshExpert = @()
                            foreach ($element in $window.FindAll($descendants, $trueCondition)) {
                                $option = $element.Current
                                if ($option.Name -and $option.Name.Contains('专家模式') -and
                                    $option.ControlType -in @($controlType::Button,$controlType::ListItem,$controlType::MenuItem,$controlType::RadioButton)) {
                                    $pattern = $null
                                    if ($element.TryGetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern, [ref]$pattern)) {
                                        $freshExpert += [ordered]@{ element = $element; pattern = $pattern }
                                    }
                                }
                            }
                            if ($freshExpert.Count -ne 1) { throw 'Expert mode verification option is not unique' }
                            $expert_selected = [bool]$freshExpert[0].pattern.Current.IsSelected
                            if ($freshOpenedByProbe) { $freshModePattern.Collapse() }
                        } elseif ($openedByProbe) { $modePattern.Collapse() }
                    } else { $modeOptions += 'selector_not_unique' }
                } catch {
                    $modeActionError = $_.Exception.GetType().Name
                    if ($_.Exception.InnerException) { $modeActionError += ':' + $_.Exception.InnerException.GetType().Name }
                    $modeOptions += ('probe_error:' + $modeActionError)
                }
            }
            $result.stage = 'before_candidate_append'
            Save-Probe
            $candidates += [ordered]@{
                process_id = $current.ProcessId
                title_tag = $titleTag
                foreground = [YuanbaoRendererAccess]::GetForegroundWindow() -eq [IntPtr]$current.NativeWindowHandle
                window_class = $current.ClassName
                native_handle = $current.NativeWindowHandle
                renderer_accessibility = $renderer
                descendant_count = $elements.Count
                control_type_counts = $counts
                matching_controls = $labels
                mode_choice_controls = $modeChoiceControls
                mode_selector_count = $modeSelectorCount
                expert_selected = $expert_selected
                expert_match_count = $expertMatchCount
                mode_action_error = $modeActionError
                mode_options = @($modeOptions | Sort-Object -Unique)
            }
        } catch {
            $result.error = $_.Exception.GetType().FullName
            $result.error_message = ([string]$_.Exception.Message).Substring(0, [Math]::Min(240, ([string]$_.Exception.Message).Length))
            $result.error_stage = $result.stage
            $result.stage = 'candidate_error'
            Save-Probe
            continue
        }
    }
    $result.candidates = $candidates
    $result.stage = 'complete'
} catch {
    $result.error = $_.Exception.GetType().FullName
    $result.error_message = ([string]$_.Exception.Message).Substring(0, [Math]::Min(240, ([string]$_.Exception.Message).Length))
    $result.stage = 'error'
}
Save-Probe
[IO.File]::WriteAllText($OutputPath + '.partial', ($result | ConvertTo-Json -Depth 10), (New-Object Text.UTF8Encoding($false)))
Move-Item -LiteralPath ($OutputPath + '.partial') -Destination $OutputPath -Force
