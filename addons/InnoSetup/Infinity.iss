#ifndef BuildDir
  #define BuildDir "C:\RetroRelayOnline\Compiled\Infinity_20261215_025359_332\dist"
#endif
[Setup]
AppId=RetroRelayOnlineInfinity
AppName=Retro Relay Online Infinity
AppVersion=200.0
AppPublisher=Michael Montgomery
DefaultDirName={localappdata}\Programs\RetroRelayOnline
DefaultGroupName=Retro Relay Online
OutputDir=setup_output
OutputBaseFilename=RetroRelayOnline-Infinity-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\RetroRelayOnline.exe

[Files]
Source: "{#BuildDir}\RetroRelayOnline.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#BuildDir}\VERSION"; DestDir: "{app}"
Source: "{#BuildDir}\sources.json"; DestDir: "{app}"; Flags: onlyifdoesntexist

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Icons]
Name: "{group}\Retro Relay Online"; Filename: "{app}\RetroRelayOnline.exe"; WorkingDir: "{app}"
Name: "{userdesktop}\Retro Relay Online"; Filename: "{app}\RetroRelayOnline.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\RetroRelayOnline.exe"; Description: "Launch Retro Relay Online"; Flags: nowait postinstall skipifsilent
