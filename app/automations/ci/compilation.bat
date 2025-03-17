@echo off
setlocal enabledelayedexpansion


call "C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin\rsvars.bat"

:: Define o diretório do RAD Studio
set BDS=C:\Program Files (x86)\Embarcadero\RAD Studio\9.0
set BDSCOMMONDIR=C:\Users\Public\Documents\RAD Studio\9.0
set FrameworkDir=C:\Windows\Microsoft.NET\Framework\v3.5
set InnoSetup=C:\Program Files (x86)\Inno Setup 5
set FrameworkVersion=v3.5
set FrameworkSDKDir=
set PATH=%FrameworkDir%;%FrameworkSDKDir%;C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin;C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin64;%PATH%
set ENV_OPTIONS=C:\WINDOWS\system32\config\systemprofile\AppData\Roaming\Embarcadero\BDS\9.0\EnvOptions.proj
set LANGDIR=EN

:: Definir caminhos de base
set BASE_PATH=C:\GitLab-Runner\builds\fFYyhU8sz\0\gko
set FRETEWIN_PATH=C:\GitLab-Runner\builds\fFYyhU8sz\0\gko\wfrete4\componentes

:: Excluir o arquivo .bpl e rodar o msbuild
call :processar "Likeon\Lkp10\Bin\DBEX\LikeonDXE.bpl" "Likeon\Lkp10\Likeon\LikeonDXE.dproj"
call :processar "Likeon\Lkp10\Bin\DBEX\LikeonEngineDXE.bpl" "Likeon\Lkp10\LikeonEngine\LikeonEngineDXE.dproj"
call :processar "Likeon\Lkp10\Bin\DBEX\LikeonPV2DXE.bpl" "Likeon\Lkp10\LikeonPV2\LikeonPV2DXE.dproj"
call :processar "FreteWin\WFrete4\Componentes\Bin\DBEX\DevExpComponents.bpl" "FreteWin\WFrete4\Componentes\DevExpComponents.dproj"
call :processar "FreteWin\WFrete4\Componentes\Bin\DBEX\PScfDXE.bpl" "FreteWin\WFrete4\Componentes\PscfDXE.dproj"


echo Processo concluído!
pause
exit /b

:: Função para excluir o .bpl e compilar o .dproj
:processar
set ARQUIVO_BPL=%BASE_PATH%\%~1
set PROJETO_DPROJ=%BASE_PATH%\%~2
set EXEC=

:: Excluir o arquivo .bpl se ele existir
if exist "!ARQUIVO_BPL!" (
    echo Excluindo arquivo: !ARQUIVO_BPL!
    del "!ARQUIVO_BPL!"
) else (
    echo Arquivo não encontrado: !ARQUIVO_BPL!
)

:: Compilar o projeto .dproj
echo Compilando projeto: !PROJETO_DPROJ!
msbuild "!PROJETO_DPROJ!" /t:Build

:: Verificar se o msbuild foi bem-sucedido
if !errorlevel! neq 0 (
    echo Erro ao compilar o projeto: !PROJETO_DPROJ!
    exit /b !errorlevel!
)

msbuild C:\GitLab-Runner\builds\fFYyhU8sz\0\gko\scf-win-srv\Bin32\Vr682\SCF_WIN_SRV_Vr682.exe

exit /b