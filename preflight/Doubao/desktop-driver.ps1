param(
    [ValidateSet('Inspect', 'InspectNewProject', 'InspectFolderPicker', 'InspectWorkspace', 'InspectPrompt', 'Run')]
    [string] $Action = 'Inspect',
    [string] $Workspace,
    [string] $PromptPath,
    [switch] $ContinueOpenProject,
    [Parameter(Mandatory=$true)] [string] $EvidenceDir,
    [ValidateRange(10,1500)] [int] $BudgetSeconds = 1500
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;

public static class DoubaoDesktopNative {
    private delegate bool EnumWindow(IntPtr window, IntPtr state);
    [DllImport("user32.dll")] private static extern bool EnumChildWindows(IntPtr window, EnumWindow callback, IntPtr state);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern int GetClassName(IntPtr window, StringBuilder name, int maxCount);
    [DllImport("oleacc.dll")] private static extern int AccessibleObjectFromWindow(IntPtr window, uint objectId, ref Guid iid, out IntPtr accessible);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetClipboardSequenceNumber();
    [DllImport("user32.dll", SetLastError=true)] private static extern IntPtr OpenInputDesktop(uint flags, bool inherit, uint access);
    [DllImport("user32.dll", CharSet=CharSet.Unicode, SetLastError=true)] private static extern bool GetUserObjectInformation(IntPtr desktop, int index, StringBuilder name, int length, out int needed);
    [DllImport("user32.dll")] private static extern bool CloseDesktop(IntPtr desktop);
    [DllImport("kernel32.dll")] private static extern uint SetThreadExecutionState(uint flags);
    [DllImport("user32.dll")] private static extern IntPtr GetDlgItem(IntPtr dialog, int id);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern IntPtr SendMessageTimeout(IntPtr window, uint message, IntPtr parameter, string text, uint flags, uint milliseconds, out IntPtr result);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] private static extern IntPtr SendMessageTimeout(IntPtr window, uint message, IntPtr parameter, StringBuilder text, uint flags, uint milliseconds, out IntPtr result);

    private const uint Continuous = 0x80000000;
    private const uint SystemRequired = 0x1;
    private const uint DisplayRequired = 0x2;
    public static bool KeepAwake() { return SetThreadExecutionState(Continuous | SystemRequired | DisplayRequired) != 0; }
    public static void ReleaseAwakeRequest() { SetThreadExecutionState(Continuous); }

    public static bool IsInteractiveDesktopAvailable() {
        const uint DesktopReadObjects = 0x1;
        const int ObjectName = 2;
        IntPtr desktop = OpenInputDesktop(0, false, DesktopReadObjects);
        if (desktop == IntPtr.Zero) return false;
        try {
            var name = new StringBuilder(256);
            int needed;
            return GetUserObjectInformation(desktop, ObjectName, name, name.Capacity * sizeof(char), out needed)
                && String.Equals(name.ToString(), "Default", StringComparison.OrdinalIgnoreCase);
        } finally { CloseDesktop(desktop); }
    }

    private static IntPtr DialogControl(IntPtr dialog, int id, string expectedClass) {
        IntPtr control = GetDlgItem(dialog, id);
        var name = new StringBuilder(256);
        if (control != IntPtr.Zero && GetClassName(control, name, name.Capacity) > 0 && name.ToString() == expectedClass) return control;
        throw new InvalidOperationException("Folder picker control " + id + " expected " + expectedClass + " but found " + (name.Length == 0 ? "none" : name.ToString()));
    }

    public static void ConfirmFolder(IntPtr dialog, string path) {
        IntPtr field = DialogControl(dialog, 1152, "Edit");
        IntPtr button = DialogControl(dialog, 1, "Button");
        if (GetForegroundWindow() != dialog) throw new InvalidOperationException("Folder picker is no longer in the foreground");
        IntPtr result;
        if (SendMessageTimeout(field, 0x000C, IntPtr.Zero, path, 2, 2500, out result) == IntPtr.Zero || result == IntPtr.Zero)
            throw new InvalidOperationException("Could not set the native folder field");
        var readback = new StringBuilder(path.Length + 16);
        if (SendMessageTimeout(field, 0x000D, (IntPtr)readback.Capacity, readback, 2, 2500, out result) == IntPtr.Zero || readback.ToString() != path)
            throw new InvalidOperationException("Folder field did not contain the exact staged path");
        if (GetForegroundWindow() != dialog || SendMessageTimeout(button, 0x00F5, IntPtr.Zero, (string)null, 2, 3500, out result) == IntPtr.Zero)
            throw new InvalidOperationException("Could not confirm the native folder picker");
    }

    public static int RequestRendererAccessibility(IntPtr root) {
        int count = 0;
        EnumChildWindows(root, (window, state) => {
            var buffer = new StringBuilder(256);
            GetClassName(window, buffer, buffer.Capacity);
            if (buffer.ToString() == "Chrome_RenderWidgetHostHWND") {
                var iid = new Guid("618736E0-3C3D-11CF-810C-00AA00389B71");
                IntPtr accessible;
                int status = AccessibleObjectFromWindow(window, 0xfffffffc, ref iid, out accessible);
                if (accessible != IntPtr.Zero) Marshal.Release(accessible);
                if (status == 0) ++count;
            }
            return true;
        }, IntPtr.Zero);
        return count;
    }
}
'@

. (Join-Path $PSScriptRoot 'desktop-composer.ps1')

$utf8 = New-Object System.Text.UTF8Encoding($false, $true)
$trueCondition = [System.Windows.Automation.Condition]::TrueCondition
$desktop = [System.Windows.Automation.AutomationElement]::RootElement
$children = [System.Windows.Automation.TreeScope]::Children
$descendants = [System.Windows.Automation.TreeScope]::Descendants
$invokePattern = [System.Windows.Automation.InvokePattern]::Pattern
$valuePattern = [System.Windows.Automation.ValuePattern]::Pattern
$controlType = [System.Windows.Automation.ControlType]

function Save-Json([string] $Name, $Value) {
    $path = Join-Path $EvidenceDir $Name
    $pending = "$path.partial"
    [IO.File]::WriteAllText($pending, ($Value | ConvertTo-Json -Depth 10), $utf8)
    Move-Item -LiteralPath $pending -Destination $path -Force
}

function Get-DoubaoWindow {
    $processIds = @((Get-Process -Name DoubaoWork -ErrorAction SilentlyContinue).Id)
    $matches = @($desktop.FindAll($children, $trueCondition) | Where-Object {
        $_.Current.ProcessId -in $processIds -and -not $_.Current.IsOffscreen -and
        $_.Current.Name -eq '豆包工作' -and $_.Current.ClassName -eq 'Chrome_WidgetWin_1'
    })
    if ($matches.Count -ne 1) { throw "Expected one visible Doubao Work main window, found $($matches.Count)" }
    return $matches[0]
}

function Find-Control($Root, [string] $Name, $Type) {
    $nameProperty = [System.Windows.Automation.AutomationElement]::NameProperty
    $typeProperty = [System.Windows.Automation.AutomationElement]::ControlTypeProperty
    $nameCondition = [System.Windows.Automation.PropertyCondition]::new($nameProperty, $Name)
    $typeCondition = [System.Windows.Automation.PropertyCondition]::new($typeProperty, $Type)
    $condition = [System.Windows.Automation.AndCondition]::new($nameCondition, $typeCondition)
    @($Root.FindAll($descendants, $condition) | Where-Object { -not $_.Current.IsOffscreen })
}

function Invoke-Control($Control) {
    $pattern = $null
    if (-not $Control.Current.IsEnabled -or -not $Control.TryGetCurrentPattern($invokePattern, [ref]$pattern)) {
        throw 'The selected control cannot be invoked'
    }
    $pattern.Invoke()
}

function Wait-Control($Root, [string] $Name, $Type, [int] $Seconds = 12) {
    $timer = [Diagnostics.Stopwatch]::StartNew()
    do {
        $matches = @(Find-Control $Root $Name $Type)
        if ($matches.Count -eq 1) { return $matches[0] }
        if ($matches.Count -gt 1) { throw "More than one $Name control matches" }
        Start-Sleep -Milliseconds 250
    } while ($timer.Elapsed.TotalSeconds -lt $Seconds)
    throw "The $Name control was not observed"
}

function Get-FolderPicker {
    $handle = [DoubaoDesktopNative]::GetForegroundWindow()
    if ($handle -eq [IntPtr]::Zero) { return }
    $candidate = [System.Windows.Automation.AutomationElement]::FromHandle($handle)
    if ($candidate.Current.Name -eq '选择文件夹' -and $candidate.Current.ClassName -eq '#32770' -and
        (Get-Process -Id $candidate.Current.ProcessId).ProcessName -eq 'DoubaoWork') { return $candidate }
}

function Get-FrontendLogs {
    $path = Join-Path $env:LOCALAPPDATA 'DoubaoWork\User Data\sdk_storage\log'
    Get-ChildItem -LiteralPath $path -Filter 'saman_frontend_*.log' -File -ErrorAction SilentlyContinue
}

function Get-WorkspaceEventCursor {
    $cursor = @{}
    foreach ($file in Get-FrontendLogs) {
        $cursor[$file.FullName] = @{ length = $file.Length; created_utc = $file.CreationTimeUtc }
    }
    return $cursor
}

function Find-WorkspaceChange($Cursor, [string] $ExactPath) {
    $event = 'general_agent_task_param_workspace_changed'
    $field = '(?i)\bresWorkspace"?\s*[:=]\s*["'']?' + [regex]::Escape($ExactPath) + '(?=["''\s,}\]]|$)'
    $limitBytes = 256KB
    foreach ($file in Get-FrontendLogs) {
        $previous = $Cursor[$file.FullName]
        $offset = 0L
        if ($previous -and $previous.created_utc -eq $file.CreationTimeUtc -and $previous.length -le $file.Length) {
            $offset = $previous.length
        }
        $available = $file.Length - $offset
        if ($available -le 0 -or $available -gt $limitBytes) { continue }
        try {
            $stream = [IO.FileStream]::new($file.FullName, 'Open', 'Read', [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete)
            try {
                [void]$stream.Seek($offset, [IO.SeekOrigin]::Begin)
                $data = New-Object byte[] $available
                $count = $stream.Read($data, 0, $available)
            } finally { $stream.Dispose() }
        } catch [IO.IOException] { continue }
        $appended = [Text.Encoding]::UTF8.GetString($data, 0, $count) -split "`r?`n"
        foreach ($line in $appended) {
            if (-not $line.Contains($event) -or $line.Replace('\\', '\') -notmatch $field) { continue }
            $hash = [Security.Cryptography.SHA256]::Create()
            try {
                $lineHash = [BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($line))).Replace('-', '').ToLowerInvariant()
            } finally { $hash.Dispose() }
            return [ordered]@{ method = 'native_workspace_change'; event = $event; source = $file.Name
                line_sha256 = $lineHash; baseline_bytes = $offset; observed_utc = [DateTimeOffset]::UtcNow.ToString('o') }
        }
    }
}

function Prepare-Workspace($Window, [switch] $ContinueInspection) {
    if (-not $Workspace) { throw 'Pass the staged workspace path' }
    $folder = Get-Item -LiteralPath $Workspace
    if (-not $folder.PSIsContainer -or ($folder.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'The staged workspace must be a local directory'
    }
    $exactPath = $folder.FullName
    $workspaceName = $folder.Name
    $projectName = 'Harness-' + ($workspaceName -split '-')[-1]
    $eventCursor = Get-WorkspaceEventCursor
    $picker = Get-FolderPicker
    $openProject = @(Find-Control $Window '创建项目' $controlType::Window)
    $state.stage = 'open_workspace_picker'
    if (-not $ContinueInspection -and ($picker -or $openProject.Count)) {
        throw 'A project or folder selection is already open'
    }
    if (-not $picker -and $openProject.Count -eq 0) {
        Invoke-Control (Wait-Control $Window '新建项目' $controlType::Button)
    }
    if (-not $picker) {
        $project = Wait-Control $Window '创建项目' $controlType::Window
        Invoke-Control (Wait-Control $project '添加本地文件夹' $controlType::Button)
        $timer = [Diagnostics.Stopwatch]::StartNew()
        do {
            Start-Sleep -Milliseconds 250
            $picker = Get-FolderPicker
        } until ($picker -or $timer.Elapsed.TotalSeconds -ge 12)
    }
    if (-not $picker) { throw 'Doubao Work folder picker did not appear' }
    $state.stage = 'select_workspace'
    [DoubaoDesktopNative]::ConfirmFolder([IntPtr]$picker.Current.NativeWindowHandle, $exactPath)
    $state.workspace_path_entered = $exactPath
    $project = Wait-Control $Window '创建项目' $controlType::Window
    $state.stage = 'verify_workspace'
    $identityTypes = @($controlType::Text, $controlType::Group, $controlType::Button, $controlType::Hyperlink)
    $timer = [Diagnostics.Stopwatch]::StartNew()
    do {
        $matched = @($project.FindAll($descendants, $trueCondition) | Where-Object {
            -not $_.Current.IsOffscreen -and $_.Current.ControlType -in $identityTypes -and
            ($_.Current.Name -in @($workspaceName, $exactPath) -or $_.Current.HelpText -eq $exactPath)
        })
        if ($matched.Count -gt 0) { break }
        Start-Sleep -Milliseconds 250
    } until ($timer.Elapsed.TotalSeconds -ge 12)
    if ($matched.Count -eq 0 -or (Get-FolderPicker)) {
        throw 'The selected folder was not confirmed in the Doubao Work project form'
    }
    $shownExactPath = @($matched | Where-Object { $_.Current.Name -eq $exactPath -or $_.Current.HelpText -eq $exactPath }).Count -gt 0
    $nameField = Wait-Control $project '项目名称' $controlType::Edit
    $value = $null
    if (-not $nameField.TryGetCurrentPattern($valuePattern, [ref]$value) -or $value.Current.IsReadOnly) {
        throw 'Project name field is not editable'
    }
    $value.SetValue($projectName)
    if ($value.Current.Value -cne $projectName) { throw 'Project name readback differs' }
    $state.stage = 'create_project'
    Invoke-Control (Wait-Control $project '创建' $controlType::Button)
    $state.project_name = $projectName
    $timer = [Diagnostics.Stopwatch]::StartNew()
    do {
        if (@(Find-Control $Window '创建项目' $controlType::Window).Count -eq 0) {
            $projectMatches = @(foreach ($type in $identityTypes) { Find-Control $Window $projectName $type })
            if ($projectMatches.Count -gt 0) { break }
        }
        Start-Sleep -Milliseconds 250
    } until ($timer.Elapsed.TotalSeconds -ge 12)
    if (-not $projectMatches.Count) { throw 'The new isolated project was not observed after creation' }
    $state.stage = 'verify_workspace_path'
    $timer.Restart()
    do {
        $pathProof = Find-WorkspaceChange $eventCursor $exactPath
        if ($pathProof) { break }
        if ($shownExactPath) {
            $pathProof = [ordered]@{ method = 'project_form_full_path'; observed_utc = [DateTimeOffset]::UtcNow.ToString('o') }
            break
        }
        Start-Sleep -Milliseconds 350
    } until ($timer.Elapsed.TotalSeconds -ge 8)
    if (-not $pathProof) { throw 'The project was created, but its full workspace path was not confirmed' }
    $state.workspace_path_proof = $pathProof
    $state.workspace_verified = $true
}

function Save-Controls($Window, [string] $FileName = 'controls.json') {
    $safeTypes = @('ControlType.Edit','ControlType.Menu','ControlType.MenuItem','ControlType.Window','ControlType.Document')
    $safeNames = '^(豆包工作|新.{0,2}任务|本地电脑|项目|新建项目|选择.{0,8}|添加.{0,8}|打开|确定|取消|浏览|工作区|文件夹|文件夹:|文件夹：|发送|停止|立即提交|按需确认|地址|地址栏|键入位置|发消息或创建任务.*|新建|创建|创建项目|完成|项目名称)$'
    $tokens = '(?:^|\s)([A-Za-z0-9_-]*(?:ProseMirror|tiptap|editor|composer|send-btn|project-selector|stop-btn|contenteditable)[A-Za-z0-9_-]*)(?=\s|$)'
    $seen = @()
    $targets = @($Window)
    $picker = Get-FolderPicker
    if ($picker) { $targets += $picker }
    foreach ($target in $targets) {
        $isDialog = $target.Current.NativeWindowHandle -ne $Window.Current.NativeWindowHandle
        $engineCondition = [System.Windows.Automation.PropertyCondition]::new(
            [System.Windows.Automation.AutomationElement]::AutomationIdProperty, 'input-engine-container'
        )
        $composerEngine = $target.FindFirst($descendants, $engineCondition)
        $composerNodes = @()
        if ($composerEngine) {
            $composerNodes = @($composerEngine.FindAll($descendants, $trueCondition) | ForEach-Object { $_.GetRuntimeId() -join ',' })
        }
        $seen += [ordered]@{ root_class = $target.Current.ClassName
            same_process = $target.Current.ProcessId -eq $Window.Current.ProcessId
            process = (Get-Process -Id $target.Current.ProcessId -ErrorAction SilentlyContinue).ProcessName
            foreground = [IntPtr]$target.Current.NativeWindowHandle -eq [DoubaoDesktopNative]::GetForegroundWindow()
            safe_root_label = if ($target.Current.Name -match $safeNames) { $target.Current.Name } else { $null }
            controls = @(
            foreach ($element in $target.FindAll($descendants, $trueCondition)) {
                try {
                    $current = $element.Current
                    if ($current.IsOffscreen -and -not $isDialog) { continue }
                    $type = $current.ControlType.ProgrammaticName
                    $classTokens = @([regex]::Matches($current.ClassName, $tokens, 'IgnoreCase') | ForEach-Object { $_.Groups[1].Value })
                    $label = if ($current.Name -match $safeNames -or ($state.project_name -and $current.Name -ceq $state.project_name)) { $current.Name } else { $null }
                    $inComposer = ($element.GetRuntimeId() -join ',') -in $composerNodes
                    $isEngine = $current.AutomationId -eq 'input-engine-container'
                    if (-not $isDialog -and -not $inComposer -and -not $isEngine -and -not $label -and $type -notin $safeTypes -and -not $classTokens -and
                        -not ($type -eq 'ControlType.Group' -and $current.IsKeyboardFocusable)) { continue }
                    $rect = $current.BoundingRectangle
                    [ordered]@{
                        name = $label; control_type = $type; enabled = $current.IsEnabled
                        focusable = $current.IsKeyboardFocusable; class_tokens = $classTokens
                        offscreen = $current.IsOffscreen
                        id = if ($isDialog -or $isEngine -or ($inComposer -and $current.AutomationId -match '^[a-z][a-z_-]{1,50}$')) { $current.AutomationId } else { $null }
                        scope = if ($inComposer -or $isEngine) { 'task_input' } else { $null }
                        has_focus = $current.HasKeyboardFocus
                        bounds = @($rect.X,$rect.Y,$rect.Width,$rect.Height)
                        supported = @($element.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName })
                    }
                } catch [System.Windows.Automation.ElementNotAvailableException] { continue }
            }
        ) }
    }
    Save-Json $FileName $seen
}

$state = [ordered]@{
    status = 'gate_failed'; stage = 'verify_interactive_desktop'; workspace_verified = $false; prompt_verified = $false
    submitted_utc = $null; finished_utc = $null; detail = $null
}
try {
    if (-not [DoubaoDesktopNative]::KeepAwake()) {
        throw 'Windows could not keep the desktop awake for this operation'
    }
    if (-not [DoubaoDesktopNative]::IsInteractiveDesktopAvailable()) {
        throw 'The interactive Windows desktop is unavailable or locked'
    }
    $state.stage = 'locate_window'
    $window = Get-DoubaoWindow
    $rendererCount = [DoubaoDesktopNative]::RequestRendererAccessibility([IntPtr]$window.Current.NativeWindowHandle)
    if ($rendererCount -lt 1) { throw 'Could not obtain the Doubao renderer accessibility interface' }
    Start-Sleep -Milliseconds 800
    $state.stage = 'inspect'
    if ($Action -eq 'InspectNewProject') {
        $buttons = @(Find-Control $window '新建项目' ([System.Windows.Automation.ControlType]::Button))
        if ($buttons.Count -ne 1) { throw "Expected one New Project button, found $($buttons.Count)" }
        Invoke-Control $buttons[0]
        Start-Sleep -Milliseconds 3500
    }
    if ($Action -eq 'InspectFolderPicker') {
        $buttons = @(Find-Control $window '添加本地文件夹' ([System.Windows.Automation.ControlType]::Button))
        if ($buttons.Count -ne 1) { throw "Expected one Add Local Folder button, found $($buttons.Count)" }
        Invoke-Control $buttons[0]
        Start-Sleep -Milliseconds 3500
    }
    if ($Action -in @('InspectWorkspace','InspectPrompt','Run')) {
        if ($ContinueOpenProject -and $Action -eq 'Run') { throw 'A frozen evaluation must start with a fresh project form' }
        Prepare-Workspace $window -ContinueInspection:$ContinueOpenProject
    }
    if ($Action -eq 'InspectPrompt') {
        $state.stage = 'inspect_prompt'
        Save-Controls $window 'controls-before-prompt.json'
        $proof = Set-TaskPrompt $window $PromptPath
        $state.prompt_verified = $proof.prompt_verified
        Save-Json 'prompt-readback.json' $proof
    }
    Save-Controls $window
    if ($Action -eq 'Run') { throw 'Automated submission requires a verified workspace picker and task lifecycle' }
    $state.status = 'inspected'
    exit 0
} catch {
    $state.detail = $_.Exception.Message
    if ($window -and $Action -ne 'Run') {
        try { Save-Controls $window 'controls-on-failure.json' } catch { Write-Warning 'Could not record controls after the failed step' }
    }
    exit 1
} finally {
    [DoubaoDesktopNative]::ReleaseAwakeRequest()
    $state.finished_utc = [DateTimeOffset]::UtcNow.ToString('o')
    Save-Json 'desktop-state.json' $state
}
