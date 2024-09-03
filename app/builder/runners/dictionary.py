import os 
import shutil
from dotenv import load_dotenv
from miscelaneous.shell_utils import execute_shell
from miscelaneous.logger import get_logger
import builder.setup.validate_settings as vs

load_dotenv()

logger = get_logger(__name__)
release = os.getenv('RELEASE_VERSION')
directory = os.getenv('GKOFRETEDIR')
outputbin = os.getenv('OUTPUTBIN')


DRIVER_ORACLE = ['ORACLE_DBEX']
DRIVER_SQL_SERVER = ['SQLSERVER_DBEX', 'SQLSERVER_DBEX2']
DIC_LOCAL_FOLDER = 'Dic'
DIC_EXE = 'PDicV2.exe'



EXECUTE_PDIC_COMMAND = f'{directory}/{DIC_LOCAL_FOLDER}/{DIC_EXE} /StIgnorarPastas:N /Release:{release} /CriarPastas:S /ESQUEMA:G'


def get_command_line(drive, version):
    return EXECUTE_PDIC_COMMAND + f' /DriverName:{drive} '\
        f'/PastaGeracaoCDS:{outputbin} '\
            f'/VersaoGeracao:{version}'


def create_dic_sqlserver(version):
    try:
        for drive in DRIVER_SQL_SERVER:
            logger.info(f'Generating Dic for {drive} to {version}')
            command_line = get_command_line(drive, version)
            
            for output_line in execute_shell(command_line):
                logger.info(output_line)
    except Exception as e:
        logger.error(f'Error: {e}')
        return


def create_dic_oracle(version):
    try:
        for drive in DRIVER_ORACLE:
            logger.info(f'Generating Dic for {drive} to {version}')
            command_line = get_command_line(drive, version)
            
            for output_line in execute_shell(command_line):
                logger.info(output_line)
    except Exception as e:
        logger.error(f'Error: {e}')
        return

def get_dictionary_executable():
    logger.info('Copying PDicV2 from prod folder to local folder...')

    SOURCE_FOLDER = 'S:/Desenvolvimento/Sistemas/FreteWin/WFrete4/Dicionario'
    FILES_TO_GET = [DIC_EXE, 'PDic.ini', 'dbexpsda40.dll', 'midas.dll']
    
    destiny = f'{directory}/{DIC_LOCAL_FOLDER}'

    if not os.path.exists(destiny):
        os.makedirs(destiny)
    
    for file in FILES_TO_GET:
        source_path = os.path.join(SOURCE_FOLDER, file)
        destiny_path = os.path.join(destiny, file)
        
        if os.path.exists(source_path):
            shutil.copy(source_path, destiny_path)
            logger.info(f'File {file} was copied for {destiny_path}')
        else:
            logger.info(f"File {file} doesn't exists in {source_path}")


def create_dictionary():
    match os.getenv('ENVIRONMENT', ''):
        case vs.ENV_HOMOLOG:
            versions = str(os.getenv('VERSIONS_HOMOLOGATION')).split(',') 
        case vs.ENV_PRODUCTION:
            versions = str(os.getenv('VERSIONS_PRODUCTION')).split(',')   
        case vs.ENV_EVENTUAL:
            versions = str(os.getenv('to be define')).split(',')      
        case _:
            pass         
    
    get_dictionary_executable()    
    
    for version in versions:
        version = f'{version[:1]}.{version[1:]}'
        create_dic_sqlserver(version)
        create_dic_oracle(version)




