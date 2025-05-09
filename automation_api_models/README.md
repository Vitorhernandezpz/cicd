

# Automação de Ambiente QA – Testes de API

Este repositório contém os scripts responsáveis por automatizar o processo de atualização e execução de testes no ambiente de QA, rodando diretamente no servidor MODELS.

###  O que o script faz
- Para e inicia o serviço Windows e o Application Pool (IIS) necessários para a API.

- Atualiza os arquivos da API e SRV com o build do dia.

- Incrementa a variável BUILD_VERSION no arquivo .env, preparando o ambiente para o próximo dia.

- É executado automaticamente por meio de um Job no Jenkins.

###  Fluxo de execução
- Às 00:01, o ambiente de Homologação roda suas rotinas.

 - Em seguida, o Jenkins executa o Job QA HOMOLOGAÇÃO, que dispara este script.

- Após a preparação do ambiente, o script QA_TEST_API é executado para validar a API.


    ![alt text](image.png)

### 🌐 Jenkins

URL de acesso: http://10.0.7.136:8080/

### Requerimento
- Python 3.9
- Permissões administrativas no servidor (para start/stop de serviços)
- O servidor models não tem git, com isso o path para o script é C:/devops



