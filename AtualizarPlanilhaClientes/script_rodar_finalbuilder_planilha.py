import subprocess
import ctypes
import sys
import logging


#  Change to admin
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except ImportError:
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


#  Necessário alteração do projeto oficial do Finalbuilder
def execute_finalbuilder(project_fbp8):
    comand = r'fbcmd.exe C:\Jenkins\jobs\AtualizarPlanilhaClientes\\teste.fbp8'

    try:
        if not is_admin():
            print("Elevando para administrador...")
            update_to_admin()

        subprocess.run(comand, check=True)
        print(
            f"Projeto FinalBuilder '{project_fbp8}' foi executado com sucesso!"
        )
    except subprocess.CalledProcessError as e:
        logging.error(
            f"Erro ao executar o projeto FinalBuilder '{project_fbp8}': {e}"
        )


if __name__ == "__main__":
    project_fbp8 = r'C:\Jenkins\jobs\AtualizarPlanilhaClientes\\teste.fbp8'
    execute_finalbuilder(project_fbp8)
