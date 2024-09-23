import os
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell
from builder.runners.delphi import display_output

load_dotenv()
logger = get_logger(__name__)


executable = "PRScf.exe"
outputbin = os.getenv("OUTPUTBIN")
signtool_path = "./app/files/signtool.exe"
certificate_path = "./app/files/SeniorSistemasSA1.pfx"

timestamp_url =  'http://timestamp.digicert.com'
certificate_password = os.getenv("CERTIFICATE_PASSWORD")

def sign_executable(signtool_path, certificate_path, timestamp_url, certificate_password, exe_path):

    commmand = [
        signtool_path,
        "sign",
        "/fd", "sha256",
        "/f", certificate_path,
        "/t", timestamp_url,
        "/p", certificate_password,
        exe_path,
    ]

    try:
        result = execute_shell(commmand)
        output = ''.join(result)
        display_output (
            f"File signed successfully: {exe_path}"
            f"Output: {output}"
        )

    except Exception as e:
        erro_mensage = (
            f"Error signing the file: {exe_path}. "
            f"Error output: {e.stderr}"
        )
        logger.error(erro_mensage)


def list_exe(outputbin, executable):
    exes = []
    for root, dirs, files in os.walk(outputbin):
        for exe in files:
            if exe == executable:
                exe_path = os.path.join(root, exe)
                exes.append(exe_path)
                sign_executable(signtool_path, certificate_path, timestamp_url, certificate_password, exe_path)
    return exes

founded_exe = list_exe(outputbin, executable)




