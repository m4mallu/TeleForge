[Setup]
AppId=TeleForge.M4Mallu
AppName=TeleForge
AppVersion=1.0.0
AppVerName=TeleForge 1.0
VersionInfoVersion=1.0.0
AppPublisher=Renjith Rajan / M4Mallu
AppPublisherURL=https://github.com/m4mallu
DefaultDirName={localappdata}\Programs\TeleForge
DefaultGroupName=TeleForge
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=TeleForge-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupIconFile=..\teleforge\assets\teleforge.ico
UninstallDisplayIcon={app}\TeleForge.exe
[Files]
Source: "..\dist\TeleForge\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\TeleForge"; Filename: "{app}\TeleForge.exe"; IconFilename: "{app}\TeleForge.exe"; AppUserModelID: "TeleForge.M4Mallu"
Name: "{group}\Uninstall TeleForge"; Filename: "{uninstallexe}"; IconFilename: "{app}\TeleForge.exe"
Name: "{userdesktop}\TeleForge"; Filename: "{app}\TeleForge.exe"; IconFilename: "{app}\TeleForge.exe"; AppUserModelID: "TeleForge.M4Mallu"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
[Run]
Filename: "{app}\TeleForge.exe"; Description: "Launch TeleForge"; Flags: nowait postinstall skipifsilent
