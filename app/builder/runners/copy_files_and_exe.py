import os
import shutil
from datetime import datetime as dt
from dotenv import load_dotenv
from miscelaneous.send_mail import send_email
from miscelaneous.logger import get_logger
from builder.runners.const import QA_EXE_VERSION
from builder.runners.zip_files import rename_prscf_files, rename_pconv_or_pmigracao_files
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

def backup_existing_pconv_files(pconv_dir, backup_dir, current_release):
    """Move arquivos PCONV existentes para pasta de backup antes de copiar novos"""
    if not os.path.exists(pconv_dir):
        logger.info(f"Directory {pconv_dir} doesn't exist, no files to backup")
        return
    
    files_to_backup = []
    for file in os.listdir(pconv_dir):
        if file.endswith('.zip') and "PCONV_" in file:
            files_to_backup.append(file)
    
    if not files_to_backup:
        logger.info("No existing PCONV files found to backup")
        return
    
    # Release anterior (atual - 1)
    previous_release = str(int(current_release) - 1)
    release_backup_dir = os.path.join(backup_dir, f'Release_{previous_release}')
    create_directory(release_backup_dir)
    
    logger.info(f"Backing up {len(files_to_backup)} PCONV files to Release_{previous_release}")
    
    for file in files_to_backup:
        source_file = os.path.join(pconv_dir, file)
        backup_file = os.path.join(release_backup_dir, file)
        
        try:
            shutil.move(source_file, backup_file)
            logger.info(f"Backed up: {file} to Release_{previous_release}/")
        except Exception as e:
            logger.error(f"Failed to backup {file}: {e}")


def copy_pconv_zip_files():
    """Copies PCONV ZIP files to DIRECTORY_PCONV with backup system"""
    relase_pconv = os.getenv("RELEASE_PCONV")
    pconv_destination = os.getenv("DIRECTORY_PCONV")
    if not pconv_destination:
        raise ValueError("DIRECTORY_PCONV not configured in .env")
    
    logger.info(f"Copying PCONV ZIP files to {pconv_destination}")
    
    backup_dir = os.path.join(pconv_destination, "Backup")
    create_directory(backup_dir)
    
    backup_existing_pconv_files(pconv_destination, backup_dir, relase_pconv)
    
    files_copied = 0
    for version in valid_versions_pconv:
        outbinpconv = os.path.join(outputbin, f'Vr{version}', 'pconv')
        
        if not os.path.exists(outbinpconv):
            logger.warning(f"PCONV source directory not found: {outbinpconv}")
            continue
    
        for root, _, files in os.walk(outbinpconv):
            for file in files:
                if file.endswith('.zip') and "PCONV_" in file and version in file:
                    source_zip = os.path.join(root, file)
                    dest_zip = os.path.join(pconv_destination, file)
                    
                    try:
                        shutil.copy2(source_zip, dest_zip)
                        logger.info(f"Copied PCONV: {file} to {pconv_destination}")
                        files_copied += 1
                    except Exception as e:
                        logger.error(f"Failed to copy PCONV {file}: {e}")
    
    logger.info(f"PCONV copy completed: {files_copied} files copied to {pconv_destination}")
    
    if files_copied == 0:
        logger.error("No PCONV files were copied! Check source directories and file patterns.")
    else:
        logger.info("PCONV files successfully copied to DIRECTORY_PCONV")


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

def copy_file_to_pconv_folder(source_file_path, folder_path_pconv_src):
    """Copy a specific file to pconv source folder before zipping"""
    if not os.path.exists(source_file_path):
        logger.warning(f"Source file not found: {source_file_path}")
        return False
    
    file_name = os.path.basename(source_file_path)
    dest_file = os.path.join(folder_path_pconv_src, file_name)
    
    try:
        shutil.copy2(source_file_path, dest_file)
        logger.info(f"Copied file: {file_name} to {folder_path_pconv_src}")
        return True
    except Exception as e:
        logger.error(f"Failed to copy file {file_name}: {e}")
        return False

def copy_pconv_and_pmigracao_qa_files():
    """Copies PCONV QA files to DIRECTORY_PCONV"""
    pconv_destination = os.getenv("DIRECTORY_PCONV")
    if not pconv_destination:
        logger.error("DIRECTORY_PCONV not configured in .env")
        return
        
    logger.info(f"Copying PCONV QA files to {pconv_destination}")
    
    for file in os.listdir(outputbin):
        if "Vr" in file:
            version = file.split("Vr")[-1]
            version_path = os.path.join(outputbin, file)         
            
            if version == QA_EXE_VERSION:
                version_path = os.path.join(outputbin, f'Vr{version}')
                N_ATTEMPTS = 10
                curr_attempt = 1
                while curr_attempt <= N_ATTEMPTS:
                    try:
                        # src_dll_pconv = f'{pconv_destination}/dbexpoda40.dll'
                        src_pmigracao = f'{outputbin}/Vr20'
                        pconv_path = os.path.join(version_path, 'pconv')
                        
                        if not os.path.exists(pconv_path):
                            raise FileNotFoundError(f"PCONV QA source directory not found: {pconv_path}")
                            
                        rename_pconv_or_pmigracao_files(pconv_path)
                        rename_pconv_or_pmigracao_files(src_pmigracao)
                        move_dict_pconv_files_to_qa(version_path)
                        
                        exe_src_pmigracao = os.path.join(src_pmigracao, 'PMigracao.exe')
                        # copy_file_to_pconv_folder(src_dll_pconv,pconv_path)
                        copy_file_to_pconv_folder(exe_src_pmigracao,pconv_destination)
                        
                        pconv_files_copied = False
                        for pconv_file in os.listdir(pconv_path):
                            if pconv_file.startswith('PConv') and pconv_file.endswith('.exe'):
                                if copy_executable(pconv_path, pconv_destination, pconv_file):
                                    pconv_files_copied = True
                                    logger.info(f"Copied PCONV QA executable: {pconv_file} to {pconv_destination}")
                        
                        if pconv_files_copied:
                            logger.info(f"Copy of PCONV QA files from {pconv_path} to {pconv_destination} was successful. Attempt {curr_attempt}/{N_ATTEMPTS}")
                        else:
                            logger.warning(f"No PCONV QA executables found to copy. Attempt {curr_attempt}/{N_ATTEMPTS}")
                        break
                    except Exception as e:
                        logger.warning(f'Failed to copy PCONV QA files. Message: {e}. Trying again... (Attempt {curr_attempt}/{N_ATTEMPTS})')
                        curr_attempt += 1
                        continue
                return
                
    logger.error(f"Failed to copy PCONV QA files after {N_ATTEMPTS} attempts")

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
            logger.info(f"Found release {target_release} in {year_month} ({candidate_path})")
            return candidate_path
        else:
            logger.info(f"Not found in {year_month}")
    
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
                
                shutil.copy2(source_zip_path, dest_zip_path)
                logger.info(f"Copy from production: {source_zip_path} to oficial {dest_zip_path}")
    
    # Rotaciona hotfix mantendo apenas os últimos (keep=3)
    rotate_releases(dest_dir, keep=3)
    
    send_email("compilador@senior.com.br","vitor.perez@senior.com.br","success","Cópia para o repositório oficial","Ola Pessoal, o pacote oficial foi copiado para o repositório oficial com sucesso.")


def copy_zip_files_to_hotfix_directory(full_release=''):
    """Copies ZIP files from DIRECTORY_PRODUCTION to DIRECTORY_HOTFIX"""
    source_dir = os.getenv("DIRECTORY_PRODUCTION")
    dest_dir = os.getenv("DIRECTORY_HOTFIX")
    
    if not source_dir or not dest_dir:
        logger.error("DIRECTORY_PRODUCTION ou DIRECTORY_HOTFIX não configurados")
        return
    
    if not full_release:
        full_release = release_version + '.' + build_version
        logger.info(f"Using release from .env: {full_release}")
    else:
        logger.info(f"Using release from API parameter: {full_release}")
    
    logger.info("Copying ZIP files from production to hotfix directory...")
    
    release_dest = os.path.join(dest_dir, full_release)
    create_directory(release_dest)
    
    source_release = locate_release_across_months(source_dir, full_release)
    
    if not source_release or not os.path.exists(source_release):
        logger.warning(f"Source release in directory_production not found: {source_release}")
        return
    
    files_copied = 0
    for root, _, files in os.walk(source_release):
        for file in files:
            if file.endswith('.zip') and "Vr" in file:
                version = file.split("Vr")[-1].split('.')[0]
                
                versions_path = os.path.join(release_dest, f"Vr{version}")
                create_directory(versions_path)

                source_zip_path = os.path.join(root, file)
                dest_zip_path = os.path.join(versions_path, file)
                
                try:
                    shutil.copy2(source_zip_path, dest_zip_path)
                    logger.info(f"Copy from production: {source_zip_path} to hotfix {dest_zip_path}")
                    files_copied += 1
                except Exception as e:
                    logger.error(f"Failed to copy {file} to hotfix: {e}")
    
    logger.info(f"Hotfix copy completed: {files_copied} files copied")

    # Rotaciona hotfix mantendo apenas o último (keep=1)
    rotate_releases(dest_dir, keep=1)

def rotate_releases(dest_dir, keep=3):
    """Remove releases antigos mantendo apenas `keep` mais recentes no diretório informado.

    Os releases são interpretados como strings separadas por ponto (ex.: "561.440")
    e ordenados numericamente por cada parte.
    """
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

    def get_release_version_parts(release_name):
        """"Converte o nome do release em uma lista de inteiros para ordenação."""
        string_parts = release_name.split('.')
    
        numeric_parts = []
        for part in string_parts:
            numeric_part = int(part)
            numeric_parts.append(numeric_part)
        return numeric_parts

    releases.sort(key=get_release_version_parts, reverse=True)

    if len(releases) > keep:
        releases_to_remove = releases[keep:]
        for old_release in releases_to_remove:
            old_release_path = os.path.join(dest_dir, old_release)
            try:
                shutil.rmtree(old_release_path)
                logger.info(f"Removed old release from directory: {old_release_path}")
            except Exception as e:
                logger.error(f"Error removing old release: {old_release_path}, Error: {e}")
    else:
        logger.info("No old releases to remove; total releases within limit.")