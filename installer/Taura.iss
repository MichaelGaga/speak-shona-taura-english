; Windows installer for Taura, built with Inno Setup 6.
; GitHub builds it on every push (see .github/workflows/build.yml).

#ifndef AppVersion
  #define AppVersion "0.2.1"
#endif

[Setup]
AppId={{B6E1B2C4-7D0A-4E57-9C2B-3F1A6D2E8C51}
AppName=Taura
AppVersion={#AppVersion}
AppVerName=Taura {#AppVersion}
AppPublisher=Mike's Modding Workshop
DefaultDirName={autopf}\Taura
DefaultGroupName=Taura
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=Taura-Setup
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\Taura.exe
UninstallDisplayName=Taura
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Put a Taura icon on the desktop"; GroupDescription: "Shortcuts:"

[Files]
Source: "..\dist\Taura\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "installed.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Taura"; Filename: "{app}\Taura.exe"
Name: "{autodesktop}\Taura"; Filename: "{app}\Taura.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Taura.exe"; Description: "Open Taura now"; Flags: nowait postinstall skipifsilent
