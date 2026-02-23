[Setup]
AppName=Advanced Auto Clicker
AppVersion=1.0
DefaultDirName={autopf}\Advanced Auto Clicker
DefaultGroupName=Advanced Auto Clicker
UninstallDisplayIcon={app}\AutoClicker.exe
Compression=lzma2
SolidCompression=yes
OutputDir=setup_output
OutputBaseFilename=AutoClicker_Installer
SetupIconFile=image.ico

[Files]
Source: "dist\AutoClicker.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Advanced Auto Clicker"; Filename: "{app}\AutoClicker.exe"
Name: "{autodesktop}\Advanced Auto Clicker"; Filename: "{app}\AutoClicker.exe"
