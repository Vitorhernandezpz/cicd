import os
import time
import subprocess
import requests
from requests.exceptions import RequestException
import logging

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')


''' Script Created to Check if the Flash Application is Active:
    This script is designed to verify whether the Flash application is running or not.
    If the application is not active, the script will automatically restart the service.'''

def verificar_servidor():

    try:
        response = requests.get("http://localhost:5000")
        if response.status_code == 200:
            logging.info("Server is running!")
            return True
        else:
            logging.error(f"Server error. Status code: {response.status_code}")
            return False
    except RequestException as e:
        logging.error(f"Error trying to access the server: {e}")
        return False


def iniciar_servidor():
    logging.info("Starting the Waitress server......")
    path_do_diretorio = "C:/devops/ci-cd/app/web"
    subprocess.Popen(["python", "main.py", "-e", "prod"], cwd=path_do_diretorio)



while True:
    if not verificar_servidor():
        logging.warning("Server is not running. Restarting...")
        iniciar_servidor()
        time.sleep(5)
    time.sleep(3600)
