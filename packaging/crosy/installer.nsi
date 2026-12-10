; Crosy Windows installer (per-user, no admin rights).
; Built by tools/crosy/package_desktop.py, which replaces @PAYLOAD@, @OUTPUT@ and @VERSION@.
Unicode true
!include "MUI2.nsh"

Name "Crosy"
OutFile "@OUTPUT@"
InstallDir "$LOCALAPPDATA\Crosy"
InstallDirRegKey HKCU "Software\Crosy" "InstallDir"
RequestExecutionLevel user
VIProductVersion "@VERSION@.0"
VIAddVersionKey "ProductName" "Crosy"
VIAddVersionKey "FileDescription" "Crosy installer"
VIAddVersionKey "FileVersion" "@VERSION@"
VIAddVersionKey "LegalCopyright" "Crosy and UniClipboard contributors (AGPL-3.0)"

!define MUI_ICON "@PAYLOAD@/icon.ico"
!define MUI_UNICON "@PAYLOAD@/icon.ico"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\unic-desktop.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Launch Crosy"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

!macro StopCrosy
  ; Stop a running copy so its files can be replaced.
  nsExec::Exec 'taskkill /F /IM unic-desktop.exe'
  nsExec::Exec 'taskkill /F /IM unicd.exe'
  nsExec::Exec 'taskkill /F /IM unic.exe'
  Sleep 800
!macroend

Section
  !insertmacro StopCrosy
  SetOutPath "$INSTDIR"
  File "@PAYLOAD@/unic-desktop.exe"
  File "@PAYLOAD@/unic.exe"
  File "@PAYLOAD@/unicd.exe"
  File "@PAYLOAD@/uniclip.cmd"
  File "@PAYLOAD@/installation.json"
  File "@PAYLOAD@/icon.ico"
  File "@PAYLOAD@/LICENSE"
  File "@PAYLOAD@/.mygo-files"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateShortcut "$SMPROGRAMS\Crosy.lnk" "$INSTDIR\unic-desktop.exe" "" "$INSTDIR\icon.ico"
  CreateShortcut "$DESKTOP\Crosy.lnk" "$INSTDIR\unic-desktop.exe" "" "$INSTDIR\icon.ico"
  WriteRegStr HKCU "Software\Crosy" "InstallDir" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Crosy" "DisplayName" "Crosy"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Crosy" "DisplayIcon" "$INSTDIR\icon.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Crosy" "DisplayVersion" "@VERSION@"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Crosy" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Crosy" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Crosy" "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'
SectionEnd

Section "Uninstall"
  !insertmacro StopCrosy
  Delete "$INSTDIR\unic-desktop.exe"
  Delete "$INSTDIR\unic.exe"
  Delete "$INSTDIR\unicd.exe"
  Delete "$INSTDIR\uniclip.cmd"
  Delete "$INSTDIR\installation.json"
  Delete "$INSTDIR\icon.ico"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\.mygo-files"
  Delete "$INSTDIR\uninstall.exe"
  Delete "$SMPROGRAMS\Crosy.lnk"
  Delete "$DESKTOP\Crosy.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Crosy"
  DeleteRegKey HKCU "Software\Crosy"
  RMDir "$INSTDIR"
SectionEnd
