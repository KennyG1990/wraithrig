Unicode true
Name "WraithRig"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\WraithRig"
RequestExecutionLevel user
SetCompressor zlib
VIProductVersion "0.1.0.0"
VIAddVersionKey "ProductName" "WraithRig"
VIAddVersionKey "FileDescription" "WraithRig Offline Motion Studio Preview installer"
VIAddVersionKey "FileVersion" "0.1.0"
VIAddVersionKey "LegalCopyright" "Third-party license notices included."

!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"

!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\WraithRig"
Var LayoutOnly

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
    StrCpy $LayoutOnly "0"
    ${GetParameters} $0
    ClearErrors
    ${GetOptions} $0 "/LAYOUT" $1
    ${IfNot} ${Errors}
        StrCpy $LayoutOnly "1"
    ${EndIf}
FunctionEnd

Section "WraithRig"
    SetShellVarContext current
    ${If} ${Silent}
    ${AndIf} $LayoutOnly != "1"
        SetErrorLevel 2
        Abort "Silent install requires /LAYOUT and a separate /D destination."
    ${EndIf}
    ${If} $LayoutOnly == "1"
    ${AndIf} $INSTDIR == "$LOCALAPPDATA\Programs\WraithRig"
        SetErrorLevel 2
        Abort "Layout mode requires a separate /D destination."
    ${EndIf}
    SetOutPath "$INSTDIR"
    SetOverwrite on
    ClearErrors
    File /r "${PAYLOAD}\*"
    ${If} ${Errors}
        SetErrorLevel 1
        Abort "Some WraithRig files could not be installed. Close WraithRig before retrying."
    ${EndIf}
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    ${If} $LayoutOnly == "1"
        FileOpen $0 "$INSTDIR\.layout-test" w
        FileClose $0
    ${Else}
        CreateDirectory "$SMPROGRAMS\WraithRig"
        CreateShortcut "$SMPROGRAMS\WraithRig\WraithRig.lnk" "$INSTDIR\WraithRig.exe" "" "$INSTDIR\WraithRig.exe"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayName" "WraithRig"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayVersion" "0.1.0 Preview"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayIcon" "$INSTDIR\WraithRig.exe"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "InstallLocation" "$INSTDIR"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "UninstallString" '$\"$INSTDIR\Uninstall.exe$\"'
        WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoModify" 1
        WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoRepair" 1
    ${EndIf}
SectionEnd

Section "Uninstall"
    SetShellVarContext current
    ${If} ${FileExists} "$INSTDIR\.layout-test"
        Delete "$INSTDIR\.layout-test"
    ${Else}
        ReadRegStr $0 HKCU "${UNINSTALL_KEY}" "InstallLocation"
        ${If} $0 == $INSTDIR
            Delete "$SMPROGRAMS\WraithRig\WraithRig.lnk"
            RMDir "$SMPROGRAMS\WraithRig"
            DeleteRegKey HKCU "${UNINSTALL_KEY}"
        ${EndIf}
    ${EndIf}
    !include "${UNINSTALL_MANIFEST}"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
SectionEnd
