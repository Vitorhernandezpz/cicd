import os
import sys
import ctypes
from miscelaneous.shell_utils import execute_shell
from miscelaneous.logger import get_logger

logger = get_logger(__file__)

def is_admin():
    """Verifica se o script está sendo executado como administrador."""
    return ctypes.windll.shell32.IsUserAnAdmin() != 0

def run_as_admin():
    if sys.argv[-1] == 'as_admin':
        return
    
    result = ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        " ".join(sys.argv) + " as_admin",
        None,
        0
    )

    if result <= 32:
        logger.error("Falha ao tentar executar o script com privilégios de administrador.")
    else:
        logger.info("Script executado com privilégios de administrador com sucesso!")
