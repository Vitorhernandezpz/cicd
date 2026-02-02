import os
import shutil
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from miscelaneous.send_mail import send_email

load_dotenv()
logger = get_logger(__name__)

outputbin = os.getenv("OUTPUTBIN")
directory_sheets = os.getenv("DIRECTORY_SHEETS")
directory_support = os.getenv("DIRECTORY_SUPPORT")

def copy_clients_sheets():
    load_dotenv()
    valid_versions = ['682', '683', '685', '686','701']  # Versões válidas para XT

    for file in os.listdir(outputbin):
        if "Vr" in file:
            version = file.split("Vr")[-1].strip()

            version_folder_name = f"Vr{version}"
            version_path = os.path.join(outputbin, file)
            logger.info(f'OUTPUTBIN dentro do método copy_clients_sheets: '+outputbin)
            logger.info(f'Version Path: '+version_path)

            if os.path.exists(version_path):
                if version in valid_versions:
                    logger.info(f"Processing XT files for version Vr{version}")

                    # Developer
                    destination_path = os.path.join(directory_sheets, version_folder_name)
                    os.makedirs(destination_path, exist_ok=True)
                    logger.info(f"================== Copying to client spreadsheet directory - DEVELOPER ACCESS ================ {destination_path}")
                    copy_destination(version_path, destination_path)

                    # Support
                    support_destination = os.path.join(directory_support, version_folder_name)
                    os.makedirs(support_destination, exist_ok=True)
                    logger.info(f"Copying to client spreadsheet directory - SUPPORT ACCESS: {support_destination}")
                    copy_destination(version_path, support_destination)

                    # XT - Developer
                    xt_path = os.path.join(destination_path, "XT")
                    os.makedirs(xt_path, exist_ok=True)
                    logger.info(f"Copying XT files to client spreadsheet directory - DEVELOPER ACCESS: {xt_path}")
                    copy_xt_files(version_path, xt_path)

                    # XT - Support
                    xt_support_path = os.path.join(support_destination, "XT")
                    os.makedirs(xt_support_path, exist_ok=True)
                    logger.info(f"Copying XT files to client spreadsheet directory - SUPPORT ACCESS: {xt_support_path}")
                    copy_xt_files(version_path, xt_support_path)

                else:
                    logger.info(f"Skipping version Vr{version} for XT, as it's not in the valid XT versions list.")

                destination_path = os.path.join(directory_sheets, version_folder_name)
                os.makedirs(destination_path, exist_ok=True)
                logger.info(f"Copying non-XT files to client spreadsheet directory - DEVELOPER ACCESS: {destination_path}")
                copy_destination(version_path, destination_path)

                # Support
                support_destination = os.path.join(directory_support, version_folder_name)
                os.makedirs(support_destination, exist_ok=True)
                logger.info(f"Copying non-XT files to client spreadsheet directory - SUPPORT ACCESS: {support_destination}")
                copy_destination(version_path, support_destination)

    update_release_file()
    logger.info("Everything was copied!")
    # send_email("compilador@senior.com.br","vitor.perez@senior.com.br,qa@gko.com.br,bruno.coutinho@senior.com.br","success","Atualizacao de planilha de clientes","Ola Pessoal, A planilha de clientes foi atualizada com sucesso.")

def copy_xt_files(version_path, destination):
    directories = ["DicSQL_DBEX", "DicORACLE_DBEX"]
    for directory in directories:
        source_dir = os.path.join(version_path, directory)
        target_dir = os.path.join(destination, directory)
        if os.path.exists(source_dir):
            shutil.copytree(source_dir, target_dir, dirs_exist_ok=True)
            logger.info(f"Copied XT directory: {source_dir} to {target_dir}")
        else:
            logger.error(f"XT directory does not exist: {source_dir}")

    xt_executable = "PRScf_XT.exe"
    source_exe = os.path.join(version_path, xt_executable)
    target_exe = os.path.join(destination, xt_executable)
    if os.path.exists(source_exe):
        shutil.copy2(source_exe, target_exe)
        logger.info(f"Copied XT executable: {source_exe} to {target_exe}")
    else:
        logger.warning(f"XT executable not found: {source_exe}")


def copy_destination(version_path, destination):
    logger.info('version path into copy_destination: '+version_path)
    dbex_path = os.path.join(destination, "dbex")
    os.makedirs(dbex_path, exist_ok=True)

    directories = ["DicSQL_DBEX", "DicORACLE_DBEX"]
    for directory in directories:
        outputbin_dir = os.path.join(version_path, directory)
        destination_dir = os.path.join(dbex_path, directory)
        if os.path.exists(outputbin_dir):
            shutil.copytree(outputbin_dir, destination_dir, dirs_exist_ok=True)
            logger.info(f"Copied directory: {outputbin_dir} to {destination_dir}")
        else:
            logger.error(f"Directory does not exist: {outputbin_dir}")

    executable = "PRScf.exe"
    origem_executavel = os.path.join(version_path, executable)
    destination_exe = os.path.join(dbex_path, executable)
    if os.path.exists(origem_executavel):
        shutil.copy2(origem_executavel, destination_exe)
        logger.info(f"Copied executable: {origem_executavel} to {destination_exe}")
    else:
        logger.warning(f"Executable not found: {origem_executavel}")


def update_release_file():
    release_file_path = os.getenv("RELEASE_TST")
    
    if not release_file_path or not os.path.exists(release_file_path):
        msg = f"Release file not found: {release_file_path}"
        logger.error(msg)
        return FileNotFoundError(msg)
    
    release = os.getenv("RELEASE_VERSION")
    current_build = os.getenv("BUILD_VERSION")

    with open(release_file_path, 'w') as file:
        correct_build = (int(current_build)-1)
        build = str(correct_build)
        env_version = f"{release}.{build}"
        file.write(env_version)
        logger.info(f"Updated version in {release_file_path} to: {env_version}")
