import subprocess
import os
import logging

logger = logging.getLogger(__name__)
def stop_iis_pool(pool_name):
    try:
        result = subprocess.run(
            [r"%SYSTEMROOT%\System32\inetsrv\appcmd", "stop", "apppool", f"/apppool.name:{pool_name}"],
            capture_output=True,
            text=True,
            shell=True
        )

        output = result.stdout.lower() + result.stderr.lower()

        if "already stopped" in output:
            logger.info(f"O application pool '{pool_name}' já estava parado.")
        elif result.returncode == 0:
            logger.info(f"O application pool '{pool_name}' foi parado com sucesso.")
        else:
            logger.error(f"Erro ao parar o application pool '{pool_name}': {result.stderr.strip() or result.stdout.strip()}")

    except Exception as e:
        logger.error(f"Erro inesperado ao tentar parar o pool '{pool_name}': {e}")


def start_iis_pool(pool_name):
    try:
        os.system(f'%SYSTEMROOT%\\System32\\inetsrv\\appcmd stop apppool /apppool.name:{pool_name}')
        logger.error(f"Application pool '{pool_name}' iniciado com sucesso.")
    except subprocess.CalledProcessError as e:
        logger.error(f"Erro ao iniciar o application pool '{pool_name}': {e}")
    except Exception as e:
        logger.error(f"Erro inesperado ao iniciar o pool '{pool_name}': {e}")

