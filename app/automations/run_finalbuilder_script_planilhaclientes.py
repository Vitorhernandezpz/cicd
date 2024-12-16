import subprocess
import ctypes
import sys
import logging


ERRO_PROJECT = "Error to run the project, please see the log in jenkins"

#  Change to admin
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except ValueError:
        return False


def update_to_admin():
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            sys.executable,
            " ".join(sys.argv),
            None,
            1
        )


def execute_finalbuilder(project_fbp8):
    comand = r'fbcmd.exe C:\Gkocorp\Desenvolvimento\compilador\Sistemas\ProjetosFinalbuilder\\PlanilhaClientes.fbp8'

    try:
        if not is_admin():
            logging.info("Elevate to administrator...")
            update_to_admin()

        subprocess.run(comand, check=True)
        logging.info(
            f'Project FinalBuilder "{project_fbp8}" was successfully executed!'
        )
    except subprocess.CalledProcessError as e:
        logging.error(
            f'Error to run the project FinalBuilder "{project_fbp8}": {e}'
        )
        raise AssertionError(ERRO_PROJECT)


if __name__ == "__main__":
    project_fbp8 = r'C:\Gkocorp\Desenvolvimento\compilador\Sistemas\ProjetosFinalbuilder\\PlanilhaClientes.fbp8'
    execute_finalbuilder(project_fbp8)