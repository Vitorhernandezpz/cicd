import os
import shutil
from datetime import datetime as dt
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from builder.runners.const import QA_EXE_VERSION
from builder.runners.zip_files import rename_prscf_files, rename_pconv_files
from builder.runners.copy_files import move_dict_pconv_files_to_qa, move_dict_pconv_files


load_dotenv()
logger = get_logger(__name__)

environment = os.getenv('ENVIRONMENT')
outputbin = os.getenv("OUTPUTBIN")
valid_versions_pconv = str(os.getenv('VERSIONS_PCONV')).split(',')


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

def get_environment_directory(env_var_prod, env_var_homolog):
    """Gets the appropriate directory based on environment"""
    environment = os.getenv('ENVIRONMENT')
    logger.info(f"Environment execution: {environment}")
    
    if environment == 'develop':
        directory = os.getenv(env_var_prod)
    elif environment == 'homolog':
        directory = os.getenv(env_var_homolog)
    else:
        logger.error("Please check what is the environment")
        return None
    
    if not directory:
        logger.error(f"Environment variable not found for {environment}")
        return None
    
    return directory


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

def copy_executable(source, destination, executable_name="PRScf.exe"):
    """Copies the executable file from the source to the destination"""

    source_executavel = os.path.join(source, executable_name)
    dest_executavel = os.path.join(destination, executable_name)

    if os.path.exists(source_executavel):
        shutil.copy2(source_executavel, dest_executavel)
        logger.info(f"Copied executable: {source_executavel} to {dest_executavel}")
        return True
    else:
        logger.warning(f"Executable was not found: {source_executavel}")
        return False

def copy_zip_files():
    destination_dir = get_environment_directory("DIRECTORY_PRODUCTION", "DIRECTORY_HOMOLOGATION")
    if not destination_dir:
        return
    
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

def copy_pconv_zip_files():
    """Copies PCONV ZIP files to production/homolog directories"""
    destination_dir = get_environment_directory("DIRECTORY_PRODUCTION", "DIRECTORY_HOMOLOGATION")
    if not destination_dir:
        return
    
    logger.info("Copying PCONV ZIP files...")
    
    month_year = os.path.join(destination_dir, f"{year}.{month}")
    release = os.path.join(month_year, full_release)
    
    for version in valid_versions_pconv:
        outbinpconv = os.path.join(outputbin,f'Vr{version}','pconv')
    
        for root, _, files in os.walk(outbinpconv):
            for file in files:
                if file.endswith('.zip') and "PCONV_" in file and version in file:
                    versions_path = os.path.join(release, f"Vr{version}")
                    create_directory(versions_path)

                    zip_path = os.path.join(root, file)
                    shutil.copy(zip_path, versions_path)
                    logger.info(f"Copy PCONV: {zip_path} to {versions_path}")


def copy_qa_files():
    directory_qa = get_environment_directory("DIRECTORY_QA_PROD", "DIRECTORY_QA_HOMOLOG")
    if not directory_qa:
        return
    logger.info("Copying files for QA area...")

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



def copy_pconv_qa_files():
    directory_qa = get_environment_directory("DIRECTORY_PCONV_QA_PROD", "DIRECTORY_PCONV_QA_HOMOLOG")
    if not directory_qa:
        return
    logger.info("Copying PCONV files for QA area...")
    
    for file in os.listdir(outputbin):
        if "Vr" in file:
            version = file.split("Vr")[-1]
            version_path = os.path.join(outputbin, file)         
            
            if version == QA_EXE_VERSION:
                version_path = os.path.join(outputbin, f'vr{version}')
                N_ATTEMPTS = 10
                curr_attempt = 1
                while curr_attempt <= N_ATTEMPTS:
                    try:
                        pconv_path = os.path.join(version_path, 'pconv')
                        rename_pconv_files(pconv_path)
                        move_dict_pconv_files_to_qa(version_path)
                        
                        pconv_files_copied = False
                        for pconv_file in os.listdir(pconv_path) if os.path.exists(pconv_path) else []:
                            if pconv_file.startswith('PConv') and pconv_file.endswith('.exe'):
                                if copy_executable(pconv_path, directory_qa, pconv_file):
                                    pconv_files_copied = True
                        
                        if pconv_files_copied:
                            logger.info(f"Copy of PCONV files from {pconv_path} to {directory_qa} was successful. Attempt {curr_attempt}-{N_ATTEMPTS}")
                        else:
                            logger.warning(f"No PCONV executables found to copy. Attempt {curr_attempt}-{N_ATTEMPTS}")
                        break
                    except Exception as e:
                        logger.warning(f'\tFail to copy PCONV QA files. Message: {e}. Trying one more time...')
                        curr_attempt += 1
                        continue
                return
                
    logger.error(f"Failed to copy PCONV files after {N_ATTEMPTS} attempts")