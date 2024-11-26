@echo on

REM Executar comandos Git
git checkout %CI_COMMIT_REF_NAME%
git pull
git merge %CI_MERGE_REQUEST_TARGET_BRANCH_NAME%

REM Compilar versão 685
SET version=685
SET directory=C:/ci-cd/app/builder/setup/delphi.py

REM Chamar o script Python para compilar os projetos
python delphi.py %version% %directory% %FrameworkDir%