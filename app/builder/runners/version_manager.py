import os
from dotenv import load_dotenv, set_key
import psycopg2
import logging
from datetime import datetime
from builder.setup.validate_settings import (
    ENV_HOMOLOG, ENV_PRODUCTION)


logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

load_dotenv()

_internal_connection = None


def set_build_on_dotenv_file(release_number, build_number):
    current_file = os.path.abspath(__file__)
    
    logging.info(f"Settin on .env file release/build for compile: {release_number}.{build_number}")
    
    project_root = os.path.abspath(os.path.join(current_file, '..', '..', '..', '..'))
    env_path = os.path.join(project_root, '.env')

    if not os.path.exists(env_path):
        raise FileNotFoundError(f".env file not found in: {env_path}")
    logging.info(f'Old Release: ' + os.environ.get("RELEASE_VERSION"))
    logging.info(f'Old Build: ' + os.environ.get("BUILD_VERSION"))
    set_key(env_path, "RELEASE_VERSION", str(release_number), quote_mode='never')
    set_key(env_path, "BUILD_VERSION", str(build_number), quote_mode='never')
    logging.info(f'Current Release após o set_key: '+ str(release_number))
    logging.info(f'Current Build após o set_key: ' + str(build_number))
    
    new_output_path = os.environ.get("BASE_OUTPUTBIN")
    new_output_path = new_output_path.removesuffix("/").removesuffix("\\")
    new_output_path = f'{new_output_path}/{release_number}_{build_number}'
    logging.info(f'Novo outputbin: ' + new_output_path)
    set_key(env_path, "OUTPUTBIN", new_output_path, quote_mode='never')


def get_db_connection():
    global _internal_connection
    if _internal_connection is None:
        DATABASE_URL = os.getenv("SQLALCHEMY_DATABASE_URI")
        _internal_connection = psycopg2.connect(DATABASE_URL)
    return _internal_connection


def get_quarter():
  """Calculates the quarter of the year for a given date.
  Returns:
      An integer representing the quarter (1-4).
  """
  return (datetime.now().month - 1) // 3 + 1

def get_homolog_release_build_number():
    environment = os.environ.get('ENVIRONMENT', ENV_HOMOLOG)
    conn = get_db_connection()
    cursor = conn.cursor()
    build_number = 0
    release_number = 0
    
    try:
        query = f"""
            SELECT release, build_number
            FROM public.versions
            where date = CURRENT_DATE
              and  environment = '{ENV_HOMOLOG}'
              and quarter = {get_quarter()}
        """
        logging.info("Executing query for get build number for today")
        cursor.execute(query)
        data = list(cursor.fetchall())
        cursor.close()

        if len(data) == 0:
            logging.info('Not found build number for today. Getting new one...')
            release_number, build_number = get_new_build_number()
        else:
            release_number, build_number = data[0][0], data[0][1]
            
            
        logging.info(f"Release/Build number for today: {release_number}.{build_number} ({environment}). Next build number: {build_number + 1}")
        return release_number, build_number
        
    except Exception as e:
        msg = f"Error trying to get build number. Message: {e}"
        logging.info(msg)
        cursor.close()
        conn.close()
        raise Exception(msg)
        

def get_new_build_number():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = f"""
    SELECT 
        build_number,
        quarter,
        release
    FROM public.versions
    WHERE environment = '{ENV_HOMOLOG}'
    ORDER BY date DESC, id DESC
    LIMIT 1;
    """
    cursor.execute(query)
    data = list(cursor.fetchall())
    build_number, quarter, release = data[0][0], data[0][1], data[0][2]
    
    next_build_number = build_number + 1 
    
    has_changed_quarter = quarter != get_quarter()
    if has_changed_quarter:
        next_build_number = 1
        release += 1
        quarter = get_quarter()
    
    logging.info(f"Environment: {ENV_HOMOLOG}")

    base_insert = f"""
    INSERT INTO public.versions("build_number",
                                "date",
                                "environment",
                                "hotfix",
                                "quarter",
                                "release")
    values( 
        {next_build_number},
        CURRENT_DATE,
        '{ENV_HOMOLOG}', 
        0, 
        EXTRACT(quarter FROM CURRENT_DATE),
        '{release}'
      )
    """
    logging.info(f'Inserção no banco do dia: '+base_insert)
    cursor.execute(base_insert)
    conn.commit()
    cursor.close()
    
    logging.info(f"Extracted next build number for today from database: {next_build_number}. "
                 f"Quarter {quarter}.")
    return release, next_build_number



def get_develop_release_for_today():
    conn = get_db_connection()
    cursor = conn.cursor()
    query = f"""
    SELECT
        release,
        build_number,
        quarter
    FROM public.versions
    WHERE environment = '{ENV_PRODUCTION}'
      and date = CURRENT_DATE
    """
    logging.info("Executing query for get develop release version for today")
    cursor.execute(query)
    data = list(cursor.fetchall())
    if len(data) == 0:
        logging.info("No develop release version was found for today")
        return 0, 0
    release, build_number = data[0][0], data[0][1]
    return release, build_number


def get_develop_build_number():
    release, build_number = get_develop_release_for_today()
    if release > 0:
        return release, build_number
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = f"""
        SELECT
            release,
            build_number AS build_number,
            quarter
        FROM public.versions
        WHERE environment = '{ENV_HOMOLOG}'
        ORDER BY date DESC, id DESC
        LIMIT 1;
        """
        logging.info("Executing query for get release version")
        cursor.execute(query)
        data = cursor.fetchall()[0]
        release, build_number, quarter = data[0], data[1], data[2]
        next_build_number = build_number + 1
        
        has_changed_quarter = quarter != get_quarter()
        if has_changed_quarter:
            next_build_number = 1
            release += 1
            quarter = get_quarter()
            
        build_number = next_build_number * 10    
        base_insert = f"""
        INSERT INTO public.versions("build_number",
                                    "date",
                                    "environment",
                                    "hotfix",
                                    "quarter",
                                    "release")
        values( 
            {build_number},
            CURRENT_DATE,
            '{ENV_PRODUCTION}', 
            0, 
            EXTRACT(quarter FROM CURRENT_DATE),
            '{release}'
        )
        """
        cursor.execute(base_insert)
        conn.commit()
        cursor.close()
        
        return release, build_number
        
    except Exception as e:
        msg = f"Error trying to get {ENV_PRODUCTION} build number. Message: {e}"
        logging.info(msg)
        cursor.close()
        conn.close()
        raise Exception(msg)        

def get_next_hotfix_version():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        query = f"""
        SELECT
            release,
            build_number
        FROM public.versions
        WHERE environment = '{ENV_PRODUCTION}'
          and hotfix = 1
          and date = CURRENT_DATE
        """
        logging.info(f"Executing query for get current Hotfix {ENV_PRODUCTION} release/build version")
        cursor.execute(query)
        data = cursor.fetchall()
        if len(data) > 0:
            release, build_number = data[0][0], data[0][1]
            return release, build_number
        
        query = f"""
            SELECT
                release,
                build_number,
                quarter
            FROM public.versions
            WHERE environment = '{ENV_PRODUCTION}'
            ORDER BY date DESC, id DESC
            LIMIT 1;
        """
        logging.info(f"No hotfix four for today. Executing query for get last {ENV_PRODUCTION} release/build version")
        cursor.execute(query)
        data = cursor.fetchall()[0]
        release, build_number = data[0], data[1]
    
        build_number += 1
        base_insert = f"""
        INSERT INTO public.versions("build_number",
                                    "date",
                                    "environment",
                                    "hotfix",
                                    "quarter",
                                    "release")
        values( 
            {build_number},
            CURRENT_DATE,
            '{ENV_PRODUCTION}', 
            1, 
            EXTRACT(quarter FROM CURRENT_DATE),
            '{release}'
        )
        """
        cursor.execute(base_insert)
        conn.commit()
        cursor.close()
        
        return release, build_number
        
    except Exception as e:
        msg = f"Error trying to get {ENV_PRODUCTION} hotfix build number. Message: {e}"
        logging.info(msg)
        cursor.close()
        conn.close()
        raise Exception(msg)      

        
def get_version_number():
    """
    Regras:
    --- Homolog
    Será um build por dia. Ex, se dia 01-jan gerou build 40, se chamar a função no mesmo dia deverá ser 40. 
    Dia seguinte, 41. Se pular os dias (ex. fim de semana), deverá ser 41 na segunda. 
    Sempre um único build por dia quando for chamado
      0
    --- Prod (release semanal/hotfix)  
    Será sempre o último build gerado (ex: 41) * 10 = 410. 
    Se for hotfix, deverá incrementar a última release gerada, ex: 411, 412, etc...
    
    """
    environment = os.environ.get('ENVIRONMENT', ENV_HOMOLOG)
    if environment == ENV_HOMOLOG:
        release_number, build_number = get_homolog_release_build_number()
    elif environment == ENV_PRODUCTION:
        release_number, build_number = get_develop_build_number()
    set_build_on_dotenv_file(release_number, build_number)
    
    
def get_hotfix_version_number():
    release_number, build_number = get_next_hotfix_version()
    set_build_on_dotenv_file(release_number, build_number)


def get_current_pconv_release():
    load_dotenv()
    current_pconv_release = os.getenv('RELEASE_PCONV')
    
    if not current_pconv_release:
        raise ValueError("RELEASE_PCONV não encontrado no arquivo .env. Verifique se a variável está configurada.")
    
    try:
        pconv_release = int(current_pconv_release)
        logging.info(f"Current PCONV release: {pconv_release}")
        return pconv_release
    except ValueError:
        raise ValueError(f"RELEASE_PCONV inválido no .env: '{current_pconv_release}'. Deve ser um número inteiro.")


def increment_pconv_release():
    """
    Incrementa RELEASE_PCONV em +1 e atualiza o .env
    
    Returns:
        int: Nova versão PCONV após incremento
    """
    current_pconv_release = get_current_pconv_release()
    new_pconv_release = current_pconv_release + 1
    
    # Atualiza o .env
    current_file = os.path.abspath(__file__)
    project_root = os.path.abspath(os.path.join(current_file, '..', '..', '..', '..'))
    env_path = os.path.join(project_root, '.env')
    
    if not os.path.exists(env_path):
        raise FileNotFoundError(f".env file not found in: {env_path}")
    
    logging.info(f"Incrementing PCONV release: {current_pconv_release} to {new_pconv_release}")
    
    set_key(env_path, "RELEASE_PCONV", str(new_pconv_release), quote_mode='never')
    
    os.environ['RELEASE_PCONV'] = str(new_pconv_release)
    
    logging.info(f"RELEASE_PCONV updated to: {new_pconv_release}")
    return new_pconv_release
