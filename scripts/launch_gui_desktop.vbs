' 24H365D Autonomous Ops GUI silent launcher (hidden PowerShell wrapper).
' Pure ASCII only: prevents Japanese Windows (CP932) wscript.exe from misreading UTF-8 bytes as DBCS lead bytes.
Option Explicit

' Declare variables used to resolve the PowerShell launcher and run it silently.
Dim objFso, strScriptDir, strPsScript, objShell

' Create FileSystemObject to locate scripts directory relative to this VBS file.
Set objFso = CreateObject("Scripting.FileSystemObject")

' Resolve the scripts directory containing this VBS launcher.
strScriptDir = objFso.GetParentFolderName(WScript.ScriptFullName)

' Build path to the target PowerShell launcher script.
strPsScript = objFso.BuildPath(strScriptDir, "launch_gui_desktop.ps1")

' Verify that the target PowerShell launcher exists before spawning PowerShell.
If Not objFso.FileExists(strPsScript) Then
    ' Display an explicit error dialog instead of failing silently.
    MsgBox "24H365D GUI launcher script was not found:" & vbCrLf & strPsScript & vbCrLf & "Check that the Issue #33 branch is checked out.", 16, "24H365D Ops Cockpit"
    ' Exit with non-zero status code when launcher script is missing.
    WScript.Quit 1
End If

' Create WScript.Shell to invoke powershell.exe cleanly without a console window.
Set objShell = CreateObject("WScript.Shell")

' Launch powershell.exe hidden (0) and asynchronously (False); PS1 handles error popups.
objShell.Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & strPsScript & """", 0, False
