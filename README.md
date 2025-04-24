

![Badge em Desenvolvimento](http://img.shields.io/static/v1?label=STATUS&message=EM%20DESENVOLVIMENTO&color=GREEN&style=for-the-badge)

# Python Automation and Validation Project

This Python project is a  automating processes aimed at continuous improvement, Delphi validation, and task orchestration in Jenkins. It is designed to provide an efficient approach for automating repetitive tasks, ensuring the integrity and validity of Delphi processes, and managing continuous integration and delivery pipelines using Jenkins.


## Requirements
Ensure that Python 3.12 or higher is installed in your environment. Additionally, you will need to install some project dependencies

```BASH
# Clone este repositório
$ git clone <https://git.senior.com.br/gko/ci-cd.git>
```
```BASH
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```
```BASH
#Instalar as dependências necessárias
pip install -r requirements.txt

Para utilizar o .env necesário realizar a descritografia do arquivo

openssl enc -aes-256-cbc -d -salt -in .env.enc -out .env -pass pass:{pegar-senha-com-devops} -pbkdf2
```

### Technologies
The following tools were used in the construction of the project:

- [Python] (https://www.python.org/)
- [Jenkins] (https://www.jenkins.io/doc/)
- [PostegreSQL] (https://www.postgresql.org/docs/)