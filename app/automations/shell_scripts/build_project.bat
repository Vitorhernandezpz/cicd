@echo off

echo Configurando o ambiente do RAD Studio...
call "C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin\rsvars.bat"


echo Alterando para o diretório do projeto...
cd "C:\Gkocorp\Desenvolvimento\compilador\Sistemas\FreteWin\wfrete4"

:: Define o diretório do RAD Studio
set BDS=C:\Program Files (x86)\Embarcadero\RAD Studio\9.0
set BDSCOMMONDIR=C:\Users\Public\Documents\RAD Studio\9.0
set FrameworkDir=C:\Windows\Microsoft.NET\Framework\v3.5
set InnoSetup=C:\Program Files (x86)\Inno Setup 5
set FrameworkVersion=v3.5
set FrameworkSDKDir=
set PATH=%FrameworkDir%;%FrameworkSDKDir%;C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin;C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin64;%PATH%
set LANGDIR=EN


REM não irá ser dessa forma pois iremos seguir com o merge do homoog para branch de desenvolvimento
echo Realizando checkout na branch homolog...
git checkout homolog

:: Atualiza o repositório com git pull
echo Fazendo pull para obter as últimas atualizações...
git pull



echo Iniciando o processo de build com MSBuild...
msbuild "Bibliotecas GKO FRETE.groupproj" /t:Build > msbuild.log 2>&1


if %errorlevel% neq 0 (
    echo Erro durante a compilação do projeto .groupproj!
    type msbuild.log
    exit /b 1
)


echo Alterando para o diretório do projeto...
cd "C:\Gkocorp\Desenvolvimento\compilador\Sistemas\FreteWin\wfrete4\Fontes"
msbuild "PrSCF685_DXE_DBEX.dproj" /t:Build > msbuild.log 2>&1

if %errorlevel% neq 0 (
    echo Erro durante a compilação do projeto .dproj!
    type msbuild.log
    exit /b %errorlevel%

)

echo Verificando erros e warnings no arquivo de log...
if exist msbuild.log (
    findstr /i "error" msbuild.log >nul
    if %errorlevel% equ 1 (
        echo Erros encontrados durante o build! Veja os detalhes abaixo:
        findstr /i "error" msbuild.log
    ) else (
        echo Nenhum erro encontrado no log.
    )

    findstr /i "warning" msbuild.log >nul
    if %errorlevel% equ 1 (
        echo Warnings encontrados durante o build, mas nao sao fatais.
        findstr /i "warning" msbuild.log
    ) else (
        echo Nenhum warning encontrado no log.
    )
)
PAUSE 10
echo Build concluído com sucesso!
@REM exit /b 0

