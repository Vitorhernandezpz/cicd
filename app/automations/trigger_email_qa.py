from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import requests
import time
import os
from dotenv import load_dotenv

load_dotenv()

def check_column():
    database_url = os.getenv("SQLALCHEMY_DATABASE_URI")

    engine = create_engine(database_url)

    Session = sessionmaker(bind=engine)
    session = Session()

    query = """
    SELECT * FROM trrresults 
    WHERE status = 'Aprovado' AND created_at = CURRENT_DATE
    """

    result = session.execute(query)
    rows = result.fetchall()

    if rows:
        trigger_jenkins_job()

    session.close()


def get_crumb(url_jenkins, user, token):

    crumb_url = f"{url_jenkins}/crumbIssuer/api/json"
    auth = (user, token)
    
    response = requests.get(crumb_url, auth=auth)
    
    if response.status_code == 200:
        crumb = response.json()['crumb']
        return crumb
    else:
        print("Falha ao obter o crumb.")
        return None

def trigger_jenkins_job():
    user = os.getenv('USER')
    url_jenkins = os.getenv('URL_JENKINS')
    job_name = "UpdatePlanilhaDeCLientes"  
    token_name = os.getenv('TOKEN') 
    
    if not url_jenkins or not user or not token_name:
        print("Faltando variáveis de ambiente necessárias.")
        return


    crumb = get_crumb(url_jenkins, user, token_name)

    if not crumb:
        print("Não foi possível obter o crumb.")
        return


    url = f"{url_jenkins}/job/{job_name}/build?token={token_name}"


    headers = {
        'Jenkins-Crumb': crumb
    }


    response = requests.post(url, headers=headers, auth=(user, token_name))
    
    if response.status_code == 201:
        print("Job disparado com sucesso!")
    else:
        print(f"Falha ao disparar o job. {response.status_code}")
        print(f"Resposta: {response.text}")
trigger_jenkins_job()



# while True:
#     check_column()
#     time.sleep(300)  # Verifica a cada 5 minutos
