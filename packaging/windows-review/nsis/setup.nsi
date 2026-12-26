; Offline, interactive first install only. build_review.py supplies inputs.nsh.
Unicode true
RequestExecutionLevel user
ManifestSupportedOS all
CRCCheck force
AllowSkipFiles off
SetCompressor /SOLID lzma
!include "LogicLib.nsh"
!include "x64.nsh"
!include "WinVer.nsh"
!include "inputs.nsh"
Name "Muse Desktop | private x64 review"
Icon "app.ico"
UninstallIcon "app.ico"
OutFile "candidate.exe"
InstallDir "$LOCALAPPDATA\Muse Desktop Review x64"
ShowInstDetails nevershow
Page instfiles
Var OwnsStage
!define WVKEY "Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"

; Input $0=pv. $1=1 only for four decimal groups and a nonzero digit.
Function ValidPV
  StrCpy $1 0
  StrCpy $2 0
  StrCpy $3 0
  StrCpy $4 0
  StrCpy $5 0
  scan:
    StrCpy $6 $0 1 $2
    StrCmp $6 "" done
    IntOp $2 $2 + 1
    StrCmp $6 "." dot
    StrCmp $6 "0" digit
    StrCmp $6 "1" positive
    StrCmp $6 "2" positive
    StrCmp $6 "3" positive
    StrCmp $6 "4" positive
    StrCmp $6 "5" positive
    StrCmp $6 "6" positive
    StrCmp $6 "7" positive
    StrCmp $6 "8" positive
    StrCmp $6 "9" positive
    Return
  positive:
    StrCpy $5 1
  digit:
    IntOp $4 $4 + 1
    IntCmp $4 5 scan scan
    Return
  dot:
    StrCmp $4 0 invalid
    StrCpy $4 0
    IntOp $3 $3 + 1
    Goto scan
  done:
    StrCmp $4 0 invalid
    StrCmp $3 3 0 invalid
    StrCpy $1 $5
  invalid:
FunctionEnd

Function .onInit
  !ifdef FIXTURE
    MessageBox MB_ICONSTOP "Synthetic compile check. There is no app inside." /SD IDOK
    SetErrorLevel 99
    Abort
  !endif
  IfSilent 0 interactive
    SetErrorLevel 10
    Abort
  interactive:
  ; Pin the destination to ignore command-line directory overrides.
  StrCpy $INSTDIR "$LOCALAPPDATA\Muse Desktop Review x64"
  ${IfNot} ${AtLeastWin10}
  ${OrIfNot} ${AtLeastBuild} 14393
  ${OrIfNot} ${IsNativeAMD64}
    MessageBox MB_ICONSTOP "This review requires Windows 10 build 14393 or newer on a 64-bit Intel or AMD PC. Check Settings > System > About. Nothing installed."
    SetErrorLevel 11
    Abort
  ${EndIf}
  SetRegView 32
  ReadRegStr $0 HKCU "${WVKEY}" "pv"
  Call ValidPV
  ${If} $1 != 1
    ReadRegStr $0 HKLM "${WVKEY}" "pv"
    Call ValidPV
  ${EndIf}
  ${If} $1 != 1
    MessageBox MB_ICONSTOP "Microsoft Edge WebView2 Runtime is missing or could not be verified. Nothing installed. See README for the Microsoft Evergreen Runtime, then try again."
    SetErrorLevel 12
    Abort
  ${EndIf}
  StrLen $0 $INSTDIR
  IntOp $0 $0 + ${PATH_ALLOWANCE}
  ${If} $0 >= 260
    MessageBox MB_ICONSTOP "Destination path too long. Nothing installed."
    SetErrorLevel 13
    Abort
  ${EndIf}
  MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 "Install a private review copy for this user only?$\r$\n$INSTDIR$\r$\n$\r$\nThis unofficial app can provide remote access to files and programs when opened. Setup does not launch it. Use only on an approved test PC." IDYES consented
    SetErrorLevel 14
    Abort
  consented:
FunctionEnd

Function CleanStage
  StrCmp $OwnsStage 1 0 done
  StrCpy $OwnsStage 0
  SetOutPath "$LOCALAPPDATA"
  Delete "$7\Uninstall.exe"
  !insertmacro UndoPayload
  ClearErrors
  RMDir "$7"
  IfErrors residual
  MessageBox MB_ICONSTOP "Setup could not finish. The temporary copy was removed. Check disk space and permissions."
  SetErrorLevel 21
  Return
  residual:
    MessageBox MB_ICONSTOP "Setup stopped. No install committed. A temporary folder needs review:$\r$\n$7"
    SetErrorLevel 22
  done:
FunctionEnd

Function .onInstFailed
  Call CleanStage
FunctionEnd

Section "Private review"
  StrCpy $7 "$INSTDIR.partial"
  StrCpy $8 "$INSTDIR"
  System::Call 'kernel32::GetFileAttributesW(w r8) i.r1'
  StrCmp $1 "-1" 0 occupied
  ; Exclusive create: never reuse another installer's stage.
  System::Call 'kernel32::CreateDirectoryW(w r7, p 0) i.r1'
  StrCmp $1 1 0 occupied
  StrCpy $OwnsStage 1
  SetOverwrite on
  !insertmacro ExtractPayload
  ClearErrors
  WriteUninstaller "$7\Uninstall.exe"
  IfErrors rollback
  ClearErrors
  SetOutPath "$LOCALAPPDATA"
  IfErrors rollback
  ; Single same-parent commit. No copy fallback and no replacement.
  System::Call 'kernel32::MoveFileW(w r7, w r8) i.r1'
  StrCmp $1 1 0 rollback
  StrCpy $OwnsStage 0
  SetErrorLevel 0
  MessageBox MB_OK "Files installed for this user at:$\r$\n$INSTDIR$\r$\nNothing launched. See README before opening Muse."
  Goto finished
  occupied:
    MessageBox MB_ICONSTOP "Destination occupied or unavailable. No files were replaced. Check permissions and look for an earlier review or .partial folder."
    SetErrorLevel 20
    Abort
  rollback:
    Call CleanStage
    Abort
  finished:
SectionEnd

UninstPage instfiles
Function un.onInit
  StrCpy $7 "$LOCALAPPDATA\Muse Desktop Review x64"
  StrCmp $INSTDIR $7 pinned
  MessageBox MB_ICONSTOP "Run Uninstall.exe from the original Muse review folder."
  Abort
  pinned:
  IfSilent stop
  MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 "Remove files installed by this review package? The bridge token, settings and logs are removed too. You will be asked about saved sign-ins." IDYES done
  stop:
  Abort
  done:
FunctionEnd
Section "Uninstall"
  ; P0 UNTESTED: token/settings/logs never survive uninstall.
  Delete "$LOCALAPPDATA\MuseDesktop\bridge-token.txt"
  Delete "$LOCALAPPDATA\MuseDesktop\bridge-settings.txt"
  Delete "$LOCALAPPDATA\MuseDesktop\bridge-log.jsonl"
  Delete "$LOCALAPPDATA\MuseDesktop\bridge-log.jsonl.1"
  IfFileExists "$LOCALAPPDATA\MuseDesktop\*.*" 0 noData
  MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 "Also delete saved sign-ins and app data in:$\r$\n$LOCALAPPDATA\MuseDesktop$\r$\nSay No if another copy of this app still uses it." IDNO noData
    RMDir /r "$LOCALAPPDATA\MuseDesktop"
  noData:
  !insertmacro UndoPayload
  Delete "$7\Uninstall.exe"
  RMDir "$7"
SectionEnd
