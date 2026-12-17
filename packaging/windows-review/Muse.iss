; Muse Desktop - Inno Setup private x64 installer candidate
; Reworked from Gregg's attached Muse.iss. Inno Setup 6.3 or newer.
; The maintainer's Build-Muse.py supplies the exact reviewed file manifest.
; Nothing is downloaded or launched by Setup.
#ifndef ReviewedPayload
  #error Use Build-Muse.py with a separately reviewed, current .NET 10 Desktop x64 self-contained payload.
#endif

#define AppName "Muse Desktop (private review x64)"
#define AppVersion "2.3.1"
#define ReviewDir "{localappdata}\Programs\Muse Desktop Review x64"
#define WebViewClient "SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"

[Setup]
AppId=MuseDesktop.PrivateReview.X64
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Unofficial Muse Desktop review
MinVersion=10.0.14393
DefaultDirName={#ReviewDir}
UsePreviousAppDir=no
DisableDirPage=yes
DisableProgramGroupPage=yes
AllowCancelDuringInstall=no
CloseApplications=no
RestartApplications=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
SetupMutex=MuseDesktopPrivateReviewX64Setup
OutputDir=.
OutputBaseFilename=Muse-Review-x64
Compression=lzma
SolidCompression=yes
WizardStyle=modern
Uninstallable=yes
UninstallDisplayIcon={app}\Muse.exe
LicenseFile=payload-license.txt

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
#include "reviewed-files.iss"

[Code]
function IsValidVersion(const Version: string): Boolean;
var
  I, Groups, Digits: Integer;
  C: Char;
  HasNonzero: Boolean;
begin
  Result := False;
  Groups := 1;
  Digits := 0;
  HasNonzero := False;
  for I := 1 to Length(Version) do
  begin
    C := Version[I];
    if C = '.' then
    begin
      if Digits = 0 then Exit;
      Groups := Groups + 1;
      Digits := 0;
    end
    else if (C >= '0') and (C <= '9') then
    begin
      Digits := Digits + 1;
      if Digits > 5 then Exit;
      if C <> '0' then HasNonzero := True;
    end
    else
      Exit;
  end;
  Result := (Groups = 4) and (Digits > 0) and HasNonzero;
end;

function CheckWebView2: Boolean;
var
  RegValue: string;
begin
  Result := False;
  if RegQueryStringValue(HKCU32, '{#WebViewClient}', 'pv', RegValue) then
    Result := IsValidVersion(RegValue);
  if not Result then
    if RegQueryStringValue(HKLM32, '{#WebViewClient}', 'pv', RegValue) then
      Result := IsValidVersion(RegValue);
end;

function InitializeSetup: Boolean;
begin
  Result := False;
  if WizardSilent then Exit;
  if not CheckWebView2 then
  begin
    MsgBox('Setup could not verify the Microsoft Edge WebView2 Runtime. Nothing installed.' + #13#10 +
      'Have your PC owner check the free Evergreen Runtime at:' + #13#10 +
      'https://developer.microsoft.com/microsoft-edge/webview2/', mbCriticalError, MB_OK);
    Exit;
  end;
  Result := True;
end;

function PrepareToInstall(var NeedsRestart: Boolean): string;
var
  FixedDestination: string;
begin
  FixedDestination := ExpandConstant('{#ReviewDir}');
  Result := '';
  if CompareText(WizardDirValue, FixedDestination) <> 0 then
    Result := 'The destination was changed. This review installer only uses the current user''s private review folder.'
  else if DirExists(FixedDestination) or FileExists(FixedDestination) then
    Result := 'The review destination already exists. Setup will not replace it. Use a clean test snapshot.';
end;
