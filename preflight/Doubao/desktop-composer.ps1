function Get-TaskComposer($Window) {
    $elementType = [System.Windows.Automation.AutomationElement]
    $scope = [System.Windows.Automation.TreeScope]::Descendants
    $group = [System.Windows.Automation.ControlType]::Group
    $textPattern = [System.Windows.Automation.TextPattern]::Pattern
    $id = [System.Windows.Automation.PropertyCondition]::new($elementType::AutomationIdProperty, 'input-engine-container')
    $groupType = [System.Windows.Automation.PropertyCondition]::new($elementType::ControlTypeProperty, $group)
    $engineCondition = [System.Windows.Automation.AndCondition]::new($id, $groupType)
    $engines = @($Window.FindAll($scope, $engineCondition) | Where-Object {
        $_.Current.IsEnabled -and -not $_.Current.IsOffscreen
    })
    if ($engines.Count -ne 1) { throw "Expected one visible task input engine, found $($engines.Count)" }

    $breakCondition = [System.Windows.Automation.PropertyCondition]::new($elementType::ClassNameProperty, 'ProseMirror-trailingBreak')
    $composers = @(foreach ($candidate in $engines[0].FindAll($scope, $groupType)) {
        $current = $candidate.Current
        if ($current.IsOffscreen -or -not $current.IsEnabled -or -not $current.IsKeyboardFocusable) { continue }
        $text = $null
        if (-not $candidate.TryGetCurrentPattern($textPattern, [ref]$text)) { continue }
        if ($current.ClassName -cmatch '(?:^|\s)ProseMirror(?:\s|$)' -or $candidate.FindFirst($scope, $breakCondition)) {
            $candidate
        }
    })
    if ($composers.Count -ne 1) { throw "Expected one visible ProseMirror task composer, found $($composers.Count)" }
    return $composers[0]
}

function Test-TaskComposerFocus($Composer, [IntPtr] $Handle) {
    if ($Handle -eq [IntPtr]::Zero -or [DoubaoDesktopNative]::GetForegroundWindow() -ne $Handle) { return $false }
    $focused = [System.Windows.Automation.AutomationElement]::FocusedElement
    if (-not $focused) { return $false }
    return ($focused.GetRuntimeId() -join ',') -ceq ($Composer.GetRuntimeId() -join ',')
}

function Set-TaskPrompt($Window, [string] $PromptPath) {
    if ([Threading.Thread]::CurrentThread.GetApartmentState() -ne [Threading.ApartmentState]::STA) {
        throw 'The task composer requires a Windows STA session'
    }
    $handle = [IntPtr] $Window.Current.NativeWindowHandle
    if ($handle -eq [IntPtr]::Zero -or [DoubaoDesktopNative]::GetForegroundWindow() -ne $handle) {
        throw 'Doubao Work must be in the foreground before entering task text'
    }

    $bytes = [IO.File]::ReadAllBytes($PromptPath)
    $offset = 0
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) { $offset = 3 }
    $encoding = [Text.UTF8Encoding]::new($false, $true)
    $prompt = $encoding.GetString($bytes, $offset, $bytes.Length - $offset)
    if (-not $prompt.Length -or $prompt.IndexOf([char]0) -ge 0) { throw 'Invalid clipboard text in the staged prompt' }
    $expected = $prompt.Replace("`r`n", "`n")

    $composer = Get-TaskComposer $Window
    $text = $composer.GetCurrentPattern([System.Windows.Automation.TextPattern]::Pattern)
    $before = $text.DocumentRange.GetText(-1).Replace("`r`n", "`n")
    if ($before -cne '' -and $before -cne "`n") { throw 'The expected task composer contains an existing draft' }

    $composer.SetFocus()
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (-not (Test-TaskComposerFocus $composer $handle) -and $timer.Elapsed.TotalSeconds -lt 3) {
        Start-Sleep -Milliseconds 100
    }
    if (-not (Test-TaskComposerFocus $composer $handle)) { throw 'Focus did not move to the verified task composer' }

    Add-Type -AssemblyName System.Windows.Forms
    $initialSequence = [DoubaoDesktopNative]::GetClipboardSequenceNumber()
    $previousClipboard = [Windows.Forms.Clipboard]::GetDataObject()
    if ([DoubaoDesktopNative]::GetClipboardSequenceNumber() -ne $initialSequence) {
        throw 'The clipboard changed before the task text could be staged'
    }
    $ourSequence = $null
    $readbackMethod = $null
    $clipboardDisposition = 'not_replaced'
    try {
        if (-not (Test-TaskComposerFocus $composer $handle) -or
            [DoubaoDesktopNative]::GetClipboardSequenceNumber() -ne $initialSequence) {
            throw 'Task composer focus or clipboard changed before paste'
        }
        [Windows.Forms.Clipboard]::SetText($prompt, [Windows.Forms.TextDataFormat]::UnicodeText)
        $ourSequence = [DoubaoDesktopNative]::GetClipboardSequenceNumber()
        if ($ourSequence -eq $initialSequence -or -not (Test-TaskComposerFocus $composer $handle) -or
            [Windows.Forms.Clipboard]::GetText([Windows.Forms.TextDataFormat]::UnicodeText) -cne $prompt -or
            [DoubaoDesktopNative]::GetClipboardSequenceNumber() -ne $ourSequence) {
            throw 'Task composer focus or staged clipboard text changed before paste'
        }
        [Windows.Forms.SendKeys]::SendWait('^v')

        $timer.Restart()
        do {
            if (-not (Test-TaskComposerFocus $composer $handle)) { throw 'The verified task composer lost focus during paste' }
            $observed = $text.DocumentRange.GetText(-1).Replace("`r`n", "`n")
            if ($observed -ceq $expected) { $readbackMethod = 'uia_textpattern_crlf'; break }
            if ($before -ceq "`n" -and $observed -ceq ($expected + "`n")) {
                $readbackMethod = 'uia_textpattern_crlf_observed_blank_break'
                break
            }
            Start-Sleep -Milliseconds 100
        } until ($timer.Elapsed.TotalSeconds -ge 5)
        if (-not $readbackMethod) { throw 'The task composer did not read back the exact staged prompt' }
    } finally {
        if ($null -ne $ourSequence -and $ourSequence -ne $initialSequence) {
            if ([DoubaoDesktopNative]::GetClipboardSequenceNumber() -eq $ourSequence) {
                try {
                    if ($null -eq $previousClipboard) {
                        [Windows.Forms.Clipboard]::Clear()
                    } else {
                        [Windows.Forms.Clipboard]::SetDataObject($previousClipboard, $true, 2, 50)
                    }
                    $clipboardDisposition = 'restored'
                } catch {
                    $clipboardDisposition = 'restore_failed'
                    Write-Warning 'The previous Windows clipboard contents could not be restored'
                }
            } else {
                $clipboardDisposition = 'external_change_preserved'
            }
        }
    }

    $sha256 = [Security.Cryptography.SHA256]::Create()
    try {
        $digest = [BitConverter]::ToString($sha256.ComputeHash($bytes)).Replace('-', '').ToLowerInvariant()
    } finally {
        $sha256.Dispose()
    }
    return [pscustomobject]@{
        prompt_verified = $true
        prompt_sha256 = $digest
        prompt_length = $prompt.Length
        readback_method = $readbackMethod
        clipboard_disposition = $clipboardDisposition
    }
}
