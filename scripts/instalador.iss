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
; Mostra a tela de boas-vindas (o Inno 6 a esconde por padrão), com o painel da marca.
DisableWelcomePage=no
OutputDir=dist\instalador
OutputBaseFilename=CadariVizzo_Setup
SetupIconFile=assets\icone_cadari_vizzo.ico
Compression=lzma2
SolidCompression=yes
; Visual da Cadari: tema escuro no azul petróleo das telas do Vizzo, sem as
; linhas divisórias, painel lateral com a fachada e as marcas (boas-vindas e
; conclusão) e o ícone do Vizzo no topo das outras telas. As imagens saem de
; scripts\gerar_imagens_instalador.py, em várias escalas para qualquer DPI.
WizardStyle=modern dark hidebevels
WizardBackColor=#081A20
WizardImageBackColor=#081A20
WizardImageFile=assets\instalador\lateral_100.png,assets\instalador\lateral_125.png,assets\instalador\lateral_150.png,assets\instalador\lateral_175.png,assets\instalador\lateral_200.png,assets\instalador\lateral_225.png,assets\instalador\lateral_250.png
WizardSmallImageFile=assets\instalador\pequena_100.png,assets\instalador\pequena_125.png,assets\instalador\pequena_150.png,assets\instalador\pequena_175.png,assets\instalador\pequena_200.png,assets\instalador\pequena_225.png,assets\instalador\pequena_250.png
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
brazilianportuguese.WelcomeLabel1=Bem-vindo ao Cadari Vizzo
brazilianportuguese.WelcomeLabel2=Este assistente vai instalar o [name/ver] no seu computador.%n%nSe o Vizzo estiver aberto, feche-o antes de continuar. Seus dados ficam na rede e não são alterados.
brazilianportuguese.FinishedHeadingLabel=Cadari Vizzo instalado
brazilianportuguese.FinishedLabelNoIcons=O [name] foi instalado.
brazilianportuguese.FinishedLabel=O [name] foi instalado e já pode ser aberto pelo atalho ou pelo menu Iniciar.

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
