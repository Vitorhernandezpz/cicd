import subprocess
import ctypes
import sys
import logging

logger = logging.getLogger(__name__)

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False

def updateToAdmin():
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        return True
    return False

def start_service(service_name):
    try:
        subprocess.run(["sc", "start", service_name], check=True)
        logger.info(f"O serviço {service_name} foi iniciado com sucesso.")
    except subprocess.CalledProcessError as e:
        logger.error(f"Erro ao iniciar o serviço {service_name}: {e}")
    except Exception as e:
        logger.error(f"Erro desconhecido ao tentar iniciar o serviço {service_name}: {e}")

def stop_service(service_name):
    try:
        subprocess.run(["sc", "stop", service_name], check=True)
        logger.info(f"O serviço {service_name} foi parado com sucesso.")
    except subprocess.CalledProcessError as e:
        logger.error(f"Erro ao parar o serviço {service_name}: {e}")
    except Exception as e:
        logger.error(f"Erro desconhecido ao tentar parar o serviço {service_name}: {e}")
