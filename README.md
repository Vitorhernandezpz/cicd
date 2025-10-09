# Compilação do GKOFRETE com python e jenkins

Este repositório contém scripts Python utilizados para automatizar a integração e entrega contínua (CI/CD) do sistema GKOFRETE, que envolve a compilação de executáveis, serviços, APIs e dicionários. O projeto é integrado ao Jenkins e tem como objetivo facilitar o processo de deploy e garantir a consistência nas versões entregues



## Requerimentos
Este projeto utiliza Python 3.12 e está localizado em C:\devops dentro do servidor ARGO. O ambiente oficial para a execução deste script é no servidor ARGO, pois é nele que estão configurados todos os elementos essenciais, como a licença Delphi, as configurações do Jenkins e outros arquivos necessários para o funcionamento adequado do sistema.


```BASH
$ git clone <https://git.senior.com.br/gko/ci-cd.git>
```
```
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```
```BASH 
pip install -r requirements.txt

Para utilizar o .env necesário realizar a descritografia do arquivo
openssl enc -aes-256-cbc -d -salt -in .env.enc -out .env -pass pass:{pegar-senha-com-devops} -pbkdf2
```

## Como Usar:

Você pode iniciar a automação da compilação executando o seguinte comando para rodar os scripts de acordo com a pipeline

```BASH
python debbug using launch.json
```


## Ambientes
Existem duas máquinas que dão suporte para as operações de devops. São elas:
\
![image info](./img/devops-gko-env.png)
 - VM argo: responsável pelo processo de compilação.
 - VM models: responsável por disponiblizar ambientes web para testes internos (APIs).


## Links uteis para Devops 

- URL JENKINS COM COMPILAÇÃO GKOFRETE: http://10.6.0.120:8080/
- URL JENKINS COM AMBIENTE QA E API: http://10.0.7.136:8080/
- SITE DEVOPS: http://10.6.0.120:5000/

## Tecnologias

- [Python] (https://www.python.org/)
- [Jenkins] (https://www.jenkins.io/doc/)
- [PostegreSQL] (https://www.postgresql.org/docs/)

## Processo de Recriação de branch Homolog

Realizar o processo toda segunda depois da liberação do oficial
Quadros das tarefas que precisam ser integradas no Jira:
- GKOPRO - SPRINT 
- GKOPRO - KANBAN 
- GKOFRT - KANBAN

Passos:
```BASH
- Acessar o projeto wfrete4 no gitlab
- Acessar a aba de branchs
- Apagar homolog-old
- Criar novo branch Homolog-old da Homolog
- Apagar branch homolog
- Criar novo branch Homolog da Develop
```
Começar os merges manuais das tarefas que estão em AG teste ou Em teste dos quadros informados acima no Jira
```BASH
- Acessar a argo e abrir o projeto c/Gkocorp/Desenvolvimento/compilador/Sistemas/FreteWin/wfrete4 no VsCode 
- Mudar para a branch homolog 
- git pull
- git reset --hard origin/homolog
- executar o comando git merge origin/nometarefa
- O notepad++ deve abrir no modo MERGE_MSG, caso tenha aberto é só fechar ele
- git push
```
