import subprocess
from pathlib import Path
import os
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell
from builder.runners.delphi import display_output

load_dotenv()
logger = get_logger(__name__)

exe_dir = os.getenv("EXE_DIR")
signtool_path = os.getenv("SIGNTOOL_PATH")
certificate_path = os.getenv("CERTIFICATE_PATH")
timestamp_url = os.getenv("TIMESTAM_URL")
certificate_password = os.getenv("CERTIFICATE_PASSWORD")

def sign_executable(file_path, signtool_path, certificate_path, timestamp_url, certificate_password):

    commmand = [
        signtool_path,
        "sign",
        "/fd", "sha256",
        "/f", certificate_path,
        "/t", timestamp_url,
        "/p", certificate_password,
        file_path
    ]

    try:
        result = execute_shell(commmand)
        output = ''.join(result)
        display_output (
            f"File signed successfully: {file_path}"
            f"Output: {output}"
        )

    except Exception as e:
        erro_mensage = (
            f"Error signing the file: {file_path}. "
            f"Error output: {e.stderr}"
        )
        logger.error(erro_mensage)

"""
Precisamos definir onde irá os executaveis quando compilados
o :parm exe_dir no momento está definido em um path gerenico apenas para testar
"""

def sign_executable_directory(exe_dir, signtool_path, certificate_path, timestamp_url, certificate_password):

    for file_path in Path(exe_dir).rglob("*.exe"):
        sign_executable(file_path, signtool_path, certificate_path, timestamp_url, certificate_password)



