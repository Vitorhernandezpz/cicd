#!/bin/bash


echo "Branch atual: $CI_COMMIT_REF_NAME"
echo "Branch alvo do Merge Request: $CI_MERGE_REQUEST_TARGET_BRANCH_NAME"


git checkout $CI_COMMIT_REF_NAME

git fetch origin


echo "Verificando histórico e integrando a branch alvo do Merge Request..."
git merge origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME --no-ff --no-edit
if [ $? -ne 0 ]; then
    echo "Merge falhou!"
    git status
    exit 1
fi

echo "Branches após o merge:"
git branch -v
git status
