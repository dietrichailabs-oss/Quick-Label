; Engineering-only unsigned build; not a public release.
#define AppName "Quick Label"
#define AppVersion "0.1.0-dev3"
[Setup]
AppId={{CBA782BF-5EA0-493A-90D1-22546757EB15}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Dietrich AI Labs
DefaultDirName={localappdata}\Programs\Dietrich AI Labs\Quick Label
DefaultGroupName=Dietrich AI Labs
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\packages
OutputBaseFilename=QuickLabel-0.1.0-dev3-Windows-x64-UNSIGNED
SetupIconFile=..\build\quick-label.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\QuickLabel.exe
CloseApplications=yes
RestartApplications=no
DisableProgramGroupPage=yes

[Files]
Source: "..\dist\QuickLabel\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\packaging\README-WINDOWS.txt"; DestDir: "{app}"; DestName: "README.txt"; Flags: ignoreversion
Source: "..\build\runtime-metadata.json"; DestDir: "{app}\notices"; Flags: ignoreversion
Source: "..\build\third-party-notices\*"; DestDir: "{app}\notices\third-party"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Quick Label"; Filename: "{app}\QuickLabel.exe"
Name: "{autodesktop}\Quick Label"; Filename: "{app}\QuickLabel.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Run]
Filename: "{app}\QuickLabel.exe"; Description: "Launch Quick Label"; Flags: nowait postinstall skipifsilent

; Do not remove documents, templates, preferences or recovery snapshots.
