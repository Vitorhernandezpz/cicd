import os
import shutil
from datetime import datetime as dt
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from builder.runners.const import QA_EXE_VERSION
from builder.runners.zip_files import rename_prscf_files


load_dotenv()
logger = get_logger(__name__)

environment = os.getenv('ENVIRONMENT')
outputbin = os.getenv("OUTPUTBIN")


release_version = os.getenv("RELEASE_VERSION")
build_version = os.getenv("BUILD_VERSION")


full_release = release_version + '.' + build_version

current_date = dt.now()
year = current_date.strftime("%Y")
month = current_date.strftime("%m")


def get_directories():
    """Gets the values of environment variables for QA homologation and production directories"""

    directory_qa_homologation = os.getenv("DIRECTORY_QA_HOMOLOG")
    directory_qa_production = os.getenv("DIRECTORY_QA_PROD")
    return directory_qa_homologation, directory_qa_production


def create_directory(path):
    os.makedirs(path, exist_ok=True)


def copy_directories(source, destination):
    """Copies specified directories from the source to the destination"""

    directories = ["DicSQL_DBEX", "DicORACLE_DBEX"]
    for directory in directories:
        source_dir = os.path.join(source, directory)
        dest_dir = os.path.join(destination, directory)

        if os.path.exists(source_dir):
            shutil.copytree(source_dir, dest_dir, dirs_exist_ok=True)
            logger.info(f"Copied directory: {source_dir} to {dest_dir}")
        else:
            logger.warning(f"Directory does not exist: {source_dir}")


def copy_executable(source, destination):
    """Copies the executable file from the source to the destination"""

    executavel = "PRScf.exe"
    source_executavel = os.path.join(source, executavel)
    dest_executavel = os.path.join(destination, executavel)

    if os.path.exists(source_executavel):
        shutil.copy2(source_executavel, dest_executavel)
        logger.info(f"Copied executable: {source_executavel} to {dest_executavel}")
    else:
        logger.warning(f"Executable was not found: {source_executavel}")


def copy_zip_files():
    environment = os.getenv('ENVIRONMENT')
    logger.info(f"Ambiente de execução: {environment}")

    if environment == 'develop':
        destination_dir = os.getenv("DIRECTORY_PRODUCTION")
    elif environment == 'homolog':
        destination_dir = os.getenv("DIRECTORY_HOMOLOGATION")
    else:
        logger.info("Please check what is de enviromnnet")
    month_year = os.path.join(destination_dir, f"{year}.{month}")
    create_directory(month_year)

    release = os.path.join(month_year, full_release)
    create_directory(release)


    for root, _, files in os.walk(outputbin):
        for file in files:
            if file.endswith('.zip') and "Vr" in file:
                version = file.split("Vr")[-1].split('.')[0]
                versions_path = os.path.join(release, f"Vr{version}")
                create_directory(versions_path)

                zip_path = os.path.join(root, file)
                shutil.copy(zip_path, versions_path)
                logger.info(f"Copy: {zip_path} to {versions_path}")




def copy_qa_files():
    environment = os.getenv('ENVIRONMENT')
    outputbin = os.getenv("OUTPUTBIN")
    
    logger.info(f"Environment execution: {environment}")
    logger.info("Copying files for QA area...")

    if environment == 'develop':
        directory_qa = os.getenv("DIRECTORY_QA_PROD")
    elif environment == 'homolog':
        directory_qa = os.getenv("DIRECTORY_QA_HOMOLOG")
    else:
        logger.info("Please check what is de enviromnnet")

    for file in os.listdir(outputbin):
        if "Vr" in file:
            version = file.split("Vr")[-1]
            version_path = os.path.join(outputbin, file)

            if version == QA_EXE_VERSION:
                N_ATTEMPTS = 10
                curr_attempt = 1
                while curr_attempt <= N_ATTEMPTS:
                    try:
                        rename_prscf_files(version_path)    
                        copy_directories(version_path, directory_qa)
                        copy_executable(version_path, directory_qa)
                        logger.info(f"Copy of {outputbin} for {directory_qa} was successful. Attempt {curr_attempt}-{N_ATTEMPTS}")
                        return
                    except Exception as e:
                        logger.warning(f'\tFail to copy QA files. Message: {e}. Trying one more time...')
                        curr_attempt += 1
                        continue
                return

    logger.error(f"Folder {QA_EXE_VERSION} was not found in:", outputbin)


