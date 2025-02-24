$sourceBranch = $env:CI_COMMIT_REF_NAME
$targetBranch = "teste"
$token = $env:CI_JOB_TOKEN
$projectId = $env:CI_PROJECT_ID
$gitlabApiUrl = "https://gitlab.example.com/api/v4/projects/$projectId/merge_requests"

if ($sourceBranch -eq "gkoinf-5537") {
    Write-Host "Criando Merge Request automaticamente..."
    $title = "Merge branch $sourceBranch into $targetBranch"
    $description = "Merge automático de $sourceBranch para $targetBranch"

    $response = Invoke-RestMethod -Uri $gitlabApiUrl -Method Post -Headers @{
        "PRIVATE-TOKEN" = $token
    } -Body @{
        "source_branch" = $sourceBranch
        "target_branch" = $targetBranch
        "title" = $title
        "description" = $description
    }

    Write-Host "Merge Request criado com sucesso!"
} else {
    Write-Host "A branch não é a develop. MR não será criado."
}
