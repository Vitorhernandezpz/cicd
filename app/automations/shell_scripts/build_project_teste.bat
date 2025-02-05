@echo off

echo Configurando o ambiente do RAD Studio...
call "C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin\rsvars.bat"


echo Alterando para o diretório do projeto...
cd "C:\GitLab-Runner\builds\vn_Vtnhin\0\gko\FreteWin\wfrete4"

:: Define o diretório do RAD Studio
set BDS=C:\Program Files (x86)\Embarcadero\RAD Studio\9.0
set BDSCOMMONDIR=C:\Users\Public\Documents\RAD Studio\9.0
set FrameworkDir=C:\Windows\Microsoft.NET\Framework\v3.5
set InnoSetup=C:\Program Files (x86)\Inno Setup 5
set FrameworkVersion=v3.5
set FrameworkSDKDir=
set PATH=%FrameworkDir%;%FrameworkSDKDir%;C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin;C:\Program Files (x86)\Embarcadero\RAD Studio\9.0\bin64;%PATH%
set LANGDIR=EN


echo ############# Compilando Bibliotecas GKOFRETE ##############
msbuild "Bibliotecas GKO FRETE.groupproj" /t:Build 

for /f "delims=" %%i in ('msbuild "Bibliotecas GKO FRETE.groupproj" /t:Build 2>&1') do (
    echo %%i
    echo %%i | findstr /i "error" >nul
    if %errorlevel% equ 0 (
        echo Erro encontrado: %%i
    )
    echo %%i | findstr /i "warning" >nul
    if %errorlevel% equ 0 (
        echo Aviso encontrado: %%i
    )
)

echo Processo de build concluído.

echo ############# Complicando PRSCF685 ##############
cd "C:\GitLab-Runner\builds\vn_Vtnhin\0\gko\FreteWin\wfrete4\Fontes"
msbuild "PrSCF685_DXE_DBEX.dproj" /t:Build 


for /f "delims=" %%i in ('msbuild "PrSCF685_DXE_DBEX.dproj" /t:Build 2>&1') do (
    echo %%i
    echo %%i | findstr /i "error" >nul
    if %errorlevel% equ 0 (
        echo Erro encontrado: %%i
    )
    echo %%i | findstr /i "warning" >nul
    if %errorlevel% equ 0 (
        echo Aviso encontrado: %%i
    )
)

PAUSE 10
echo Build concluído com sucesso!
@REM exit /b 0

