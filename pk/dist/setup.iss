[Setup]
AppName=Фармдистрибьютор Серия
AppVersion=1.0
DefaultDirName={autopf}\FarmSeria
DefaultGroupName=Фармдистрибьютор Серия
OutputBaseFilename=Setup
OutputDir=.
Compression=lzma
SolidCompression=yes

[Files]
Source: "FarmSeria.exe"; DestDir: "{app}"

[Icons]
Name: "{autodesktop}\Фармдистрибьютор Серия"; Filename: "{app}\FarmSeria.exe"
Name: "{group}\Фармдистрибьютор Серия"; Filename: "{app}\FarmSeria.exe"