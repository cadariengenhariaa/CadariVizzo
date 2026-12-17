; Script do Inno Setup para gerar o instalador do Cadari Vizzo.
; Gerado por scripts\gerar_executavel.bat, que passa a versão do programa
; (/DMyAppVersion=X.Y.Z, lida de src\cadari_vizzo\__init__.py).
; Saída: dist\instalador\CadariVizzo_Setup.exe, a partir de dist\CadariVizzo\.

#define MyAppName "Cadari Vizzo"
#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif
#define MyAppPublisher "Cadari Engenharia"
#define MyAppExeName "CadariVizzo.exe"

[Setup]
AppId={{B3F2C9A1-6D4E-4B8A-9C2F-1A7E5D3B8F6C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
; Caminhos relativos partem da raiz do repositório (este arquivo fica em scripts\).
SourceDir=..
AppPublisher={#MyAppPublisher}
; Instala só para o usuário atual, sem precisar de permissão de administrador
; — importante num ambiente corporativo onde nem todo mundo tem acesso admin.
DefaultDirName={localappdata}\Programs\{#MyAppName}
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
OutputDir=dist\instalador
OutputBaseFilename=CadariVizzo_Setup
SetupIconFile=assets\icone_cadari_vizzo.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos adicionais:"

[InstallDelete]
; Atualização: apaga as bibliotecas da versão anterior antes de copiar as novas.
; Sem isso sobram arquivos de outra versão do Python em _internal (a 1.0.0 era
; Python 3.12) e o programa novo não abre (python312.dll conflicts...).
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\CadariVizzo\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Abrir o {#MyAppName} agora"; Flags: nowait postinstall skipifsilent
