
Write-Host "Branch atual: $env:CI_COMMIT_REF_NAME"
Write-Host "Branch alvo do Merge Request: $env:CI_MERGE_REQUEST_TARGET_BRANCH_NAME"

Write-Host "Executando script específico..."
python cd C:/para/seu/script.py || { Write-Host "Falha ao executar o script Python"; exit 1 }



Write-Host "Build e testes concluídos com sucesso!"
