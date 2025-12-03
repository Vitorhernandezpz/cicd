import os
import shutil
from datetime import datetime as dt
from dotenv import load_dotenv
from miscelaneous.send_mail import send_email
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

def locate_release_across_months(source_dir, target_release):
    """
    Busca um release específico no mês atual e no mês anterior
    
    Resolve o problema de releases compiladas em mês anterior mas aprovadas em mês atual
    Exemplo: Release 561.440 compilada em novembro, mas TRR aprovado em dezembro
    """
    current_date = dt.now()
    
    logger.info(f"Searching for release {target_release} in current and previous month...")
    
    for months_back in range(2):
        # Calcula a data do mês a verificar
        year_to_check = current_date.year
        month_to_check = current_date.month - months_back
        
        # Ajusta ano se mês ficou negativo
        if month_to_check <= 0:
            month_to_check += 12
            year_to_check -= 1
        
        year_month = f"{year_to_check}.{month_to_check:02d}"
        candidate_path = os.path.join(source_dir, year_month, target_release)
        logger.info(f"Checking if exists: {candidate_path}")
        
        if os.path.exists(candidate_path):
            logger.info(f"✓ Found release {target_release} in {year_month} ({candidate_path})")
            return candidate_path
        else:
            logger.info(f"✗ Not found in {year_month}")
    
    logger.error(f"Release {target_release} not found in current or previous month in {source_dir}")
    return None

def copy_zip_files_to_official_directory(full_release=''):
    """Copies ZIP files from DIRECTORY_PRODUCTION to DIRECTORY_OFICIAL_PRODUCTION"""
    source_dir = os.getenv("DIRECTORY_PRODUCTION")
    dest_dir = os.getenv("DIRECTORY_OFICIAL")
    
    if not source_dir or not dest_dir:
        logger.error("DIRECTORY_PRODUCTION ou DIRECTORY_OFICIAL_PRODUCTION não configurados")
        return
    
    if not full_release:
        full_release = release_version + '.' + build_version
        logger.info(f"Using release from .env: {full_release}")
    else:
        logger.info(f"Using release from API parameter: {full_release}")
    
    logger.info("Copying ZIP files from production to official production...")
    
    release_dest = os.path.join(dest_dir, full_release)
    create_directory(release_dest)
    
    source_release = locate_release_across_months(source_dir, full_release)
    
    if not source_release or not os.path.exists(source_release):
        logger.warning(f"Source release in directory_production not found: {source_release}")
        return
    
    for root, _, files in os.walk(source_release):
        for file in files:
            if file.endswith('.zip') and "Vr" in file:
                version = file.split("Vr")[-1].split('.')[0]
                
                versions_path = os.path.join(release_dest, f"Vr{version}")
                create_directory(versions_path)

                source_zip_path = os.path.join(root, file)
                dest_zip_path = os.path.join(versions_path, file)
                
                shutil.copy(source_zip_path, dest_zip_path)
                logger.info(f"Copy from production: {source_zip_path} to oficial {dest_zip_path}")
    
    rotate_official_releases(dest_dir, full_release)
    
    send_email("compilador@senior.com.br","vitor.perez@senior.com.br","success","Cópia para o repositório oficial","Ola Pessoal, o pacote oficial foi copiado para o repositório oficial com sucesso.")


def rotate_official_releases(dest_dir, current_release):
    """Mantém apenas os últimos 5 releases no diretório oficial removendo os mais antigos"""
    if not os.path.exists(dest_dir):
        return
    
    releases = []
    for item in os.listdir(dest_dir):
        item_path = os.path.join(dest_dir, item)
        if os.path.isdir(item_path) and '.' in item:
            parts = item.split('.')
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                releases.append(item)
            else:
                logger.warning(f"Skipping invalid release format: {item}")

    # Ordena os releases (mais recente primeiro)
    # Converte cada release "X.Y" em lista de números [X, Y] para ordenação numérica correta
    # Exemplo: "1.10" vira [1, 10], que é maior que "1.2" -> [1, 2]
    
    def get_release_version_parts(release_name):
        string_parts = release_name.split('.')
    
        numeric_parts = []
        for part in string_parts:
            numeric_part = int(part)
            numeric_parts.append(numeric_part)
        return numeric_parts
    
    releases.sort(key=get_release_version_parts, reverse=True)
    
    if len(releases) > 5:
        releases_to_remove = releases[5:]  # Mantém apenas os primeiros 5
        for old_release in releases_to_remove:
            if old_release != current_release:  # Não remove o release atual
                old_release_path = os.path.join(dest_dir, old_release)
                try:
                    shutil.rmtree(old_release_path)
                    logger.info(f"Removed old release from official directory: {old_release_path}")
                except Exception as e:
                    logger.error(f"Error removing old release: {old_release_path}, Error: {e}")
    else:
        logger.info("No old releases to remove; total releases within limit.")


