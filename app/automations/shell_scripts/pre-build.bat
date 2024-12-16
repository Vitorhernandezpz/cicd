@echo on

REM Exibindo as variáveis de branch
echo Branch atual: %CI_COMMIT_REF_NAME%
echo Branch alvo do Merge Request: %CI_MERGE_REQUEST_TARGET_BRANCH_NAME%

REM Checkout da branch atual
git checkout %CI_COMMIT_REF_NAME%

REM Fazendo o merge com a branch alvo
echo Fazendo o MR para a branch %CI_MERGE_REQUEST_TARGET_BRANCH_NAME%...
git merge origin/%CI_MERGE_REQUEST_TARGET_BRANCH_NAME% --ff-only

REM Verificando se o merge falhou
if %errorlevel% neq 0 (
    echo Merge falhou!
    git status
    exit /b 1
)

REM Exibindo o status após o merge
echo Branches após o merge:
git branch -v
git status