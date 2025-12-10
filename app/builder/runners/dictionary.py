import os
import shutil
import multiprocessing
from dotenv import load_dotenv
from miscelaneous.shell_utils import execute_shell
from miscelaneous.logger import get_logger
import builder.setup.validate_settings as vs
from builder.runners.copy_files import move_dict_pconv_files

load_dotenv()

logger = get_logger(__name__)
release = os.getenv('RELEASE_VERSION')
directory = os.getenv('GKOFRETEDIR')
outputbin = os.getenv('OUTPUTBIN')
relese_pconv = os.getenv('RELEASE_PCONV')


DRIVER_ORACLE = ['ORACLE_DBEX']
DRIVER_SQL_SERVER = ['SQLSERVER_DBEX']
DIC_LOCAL_FOLDER = 'Dic'
DIC_EXE = 'PDicV2.exe'


EXECUTE_PDIC_COMMAND_GFWIN = f'{directory}/{DIC_LOCAL_FOLDER}/{DIC_EXE} /StIgnorarPastas:N /PastaGeracaoCDS:{outputbin} /Release:{release} /CriarPastas:S /ESQUEMA:G'

EXECUTE_PDIC_COMMAND_PCONV = f'{directory}/{DIC_LOCAL_FOLDER}/{DIC_EXE} /esquema:G /Release:{relese_pconv} /StGerarCDS:N /CriarPastas:S /Geracao:CONVERSOR'


def get_command_line(drive, system, version=''):
    if system == 'gfwin':
        return EXECUTE_PDIC_COMMAND_GFWIN + f' /DriverName:{drive}'\
                f' /VersaoGeracao:{version}'
    elif system == 'pconv':
        version_formatted = version.replace('.','')
        return EXECUTE_PDIC_COMMAND_PCONV + f' /DriverName:{drive}'\
                f' /VersaoGeracao:5.62'\
                f' /PastaGeracaoCDS:{outputbin}/Vr{version_formatted}/pconv'
    else:
        raise ValueError(f"Invalid system '{system}'. Expected 'gfwin' or 'pconv'.")
    
def create_dic(drivers, version='',system='gfwin'):
    try:
        for drive in drivers:
            if system == 'gfwin':
                command_line = get_command_line(drive, system, version)
                logger.info(f'\t\tGenerating Dic for {drive} to v{version}. Command line: {command_line}')
            elif system == 'pconv':
                command_line = get_command_line(drive, system,version)
                logger.info(f'\t\tGenerating Dic for {drive}. Command line: {command_line}')
            else:
                raise ValueError(f"Invalid system '{system}'. Expected 'gfwin' or 'pconv'.")
                
            for output_line in execute_shell(command_line):
                logger.info(output_line)
    except Exception as e:
        logger.error(f'\t\tError: {e}')
        return

def get_dictionary_exe_from_repo():
    SOURCE_FOLDER = '//gko-dell/gkofl/Desenvolvimento/Sistemas/FreteWin/WFrete4/Dicionario'
    DIC_FILES = [DIC_EXE, 'PDic.ini', 'dbexpsda40.dll', 'midas.dll']
    
    logger.info('Copying PDic binary files from remote repo to local folder...')
    
    destiny_folder = f'{directory}/{DIC_LOCAL_FOLDER}'
    logger.info(f'Remote repo folder: {SOURCE_FOLDER}')
    logger.info(f'Destiny local folder: {destiny_folder}')

    if not os.path.exists(destiny_folder):
        os.makedirs(destiny_folder)

    for dic_file in DIC_FILES:
        source_path = os.path.join(SOURCE_FOLDER, dic_file)
        destiny_folder_path = os.path.join(destiny_folder, dic_file)

        if os.path.exists(source_path):
            try:
                shutil.copy(source_path, destiny_folder_path)
                logger.info(f'\t{dic_file} was copied for {destiny_folder_path}')
            except Exception as e:
                raise Exception(f'\tError trying to copy {dic_file} to destiny folder {destiny_folder}. Message: {e}')
        else:
            raise FileNotFoundError(f"{dic_file} doesn't exists in {source_path}")


def wrapper_func(queue, func, *args):
    try:
        func(*args)
        queue.put(None)
    except Exception as e:
        queue.put(e)

def run_with_timeout(func, args=()):
    TIMEOUT_FOR_PROCESS = 60
    queue = multiprocessing.Queue()
    process = multiprocessing.Process(target=wrapper_func,
                                      args=(queue, func, *args))
    process.start()
    process.join(TIMEOUT_FOR_PROCESS)

    if process.is_alive():
        logger.error(f'\t\t{func.__name__} is stuck for more than {TIMEOUT_FOR_PROCESS} seconds!')
        process.terminate()
        process.join()
        return False
    
    result = queue.get()
    if result is None:
        logger.info(f'\t\t{func.__name__} completed successfully.')
        process.terminate()
        process.join()
        return True
    else:
        logger.error(f'\t\t{func.__name__} failed with error: {result}')
        process.terminate()
        process.join()
        return False
    
def create_dictionary_gfwin():
    match os.getenv('ENVIRONMENT', ''):
        case vs.ENV_HOMOLOG:
            versions = str(os.getenv('VERSIONS_HOMOLOGATION')).split(',')
        case vs.ENV_PRODUCTION:
            versions = str(os.getenv('VERSIONS_PRODUCTION')).split(',')
        case vs.ENV_EVENTUAL:
            versions = str(os.getenv('to be define')).split(',')
        case _:
            pass
    
    get_dictionary_exe_from_repo()
    
    logger.info(f'Versions to generate Dic: {versions}')

    N_ATTEMPTS = 10
    curr_attempt = 1
    while curr_attempt <= N_ATTEMPTS:
        logger.info(f'Generating Dic files (*.cds). Attempt: {curr_attempt}-{N_ATTEMPTS}')
        try:
            for version in versions:
                version_formatted = f'{version[:1]}.{version[1:]}'
                logger.info(f'\tProcessing version {version_formatted}')

                if not run_with_timeout(create_dic, args=(DRIVER_SQL_SERVER,version_formatted,'gfwin')):
                    raise Exception(f'\tSkipping {version_formatted} attempt {curr_attempt}-{N_ATTEMPTS} '
                                    'due to error or timeout in create_dic_sqlserver.')

                if not run_with_timeout(create_dic, args=(DRIVER_ORACLE,version_formatted,'gfwin')):
                    raise Exception(f'\tSkipping {version_formatted}  attempt {curr_attempt}-{N_ATTEMPTS} '
                                    'due to error or timeout in create_dic_oracle.')
            break 
        except Exception as e:
            logger.warning(f'\t{e}. Trying one more time...')
            curr_attempt += 1
            continue
        
    if curr_attempt == N_ATTEMPTS:
        raise Exception('Error trying to generate Dic files and number of '
                       f'attempts ({curr_attempt}) was reached max time ({N_ATTEMPTS}).')
    

def create_dictionary_pconv():
    """Function that creates the dictionary for pconv"""
    get_dictionary_exe_from_repo()
    versions = str(os.getenv('VERSIONS_PCONV')).split(',')
    
    N_ATTEMPTS = 10
    curr_attempt = 1
    while curr_attempt <= N_ATTEMPTS:
        logger.info(f'Generating Dic files (*.cds). Attempt: {curr_attempt}-{N_ATTEMPTS}')
        try:
            
            for version in versions:
                version_formatted = f'{version[:1]}.{version[1:]}'
                logger.info(f'\tProcessing version {version_formatted}')

                if not run_with_timeout(create_dic, args=(DRIVER_SQL_SERVER,version_formatted,'pconv')):
                    raise Exception(f'\tAttempt {curr_attempt}-{N_ATTEMPTS} '    
                                    'due to error or timeout in create_dic_sqlserver.')
                
                
                if not run_with_timeout(create_dic, args=(DRIVER_ORACLE,version_formatted,'pconv')):
                    raise Exception(f'\tAttempt {curr_attempt}-{N_ATTEMPTS} '
                                    'due to error or timeout in create_dic_oracle.')
                    
                move_dict_pconv_files(version)
            break
        except Exception as e:
            logger.warning(f'\t{e}. Trying one more time...')
            curr_attempt += 1
            continue
        
    if curr_attempt == N_ATTEMPTS:
        raise Exception('Error trying to generate Dic files and number of '
                       f'attempts ({curr_attempt}) was reached max time ({N_ATTEMPTS}).')
