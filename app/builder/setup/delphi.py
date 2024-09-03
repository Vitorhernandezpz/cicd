import os 
import logging
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell
import subprocess

logger = get_logger(__name__)
path_dictionary = os.getenv('PATH_DICTONARY')
directory = os.getenv('GKOFRETEDIR')


def validate_paths(expected_paths):

    results = {}
    
    for path_name, expected_value in expected_paths.items():
        actual_value = os.getenv(path_name)
        if actual_value == expected_value:
            results[path_name] = 'Validate'
        else:
            results[path_name] = f'Invalidated: Expected {expected_value}, Found {actual_value}'
    
    return results

def check_paths():
    load_dotenv()
    
    expected_paths = {
        'LIBRARY_PATH': os.getenv('LIBRARY_PATH'), 
        'BROWSING_PATH': os.getenv('BROWSING_PATH'),
        'COMPLEMENT_PATH': 
            [os.getenv('PACKAGE_OUTPUT_DIRECTORY'),
            os.getenv('DCPOUTPUT_DIRECTORY'),
            os.getenv('UNIT_SCOPE_NAMES'),
            os.getenv('DEBUG_DCU_PATH'),
            os.getenv('HPP_OUTPUT_DIRECTORY')]

    }
    results = validate_paths(expected_paths)
    
    for path, status in results.items():
        logging.warning(f'{path}: {status}')
        
        
        
def check_delphi_files():
    # To be implemented
    pass


def delete_dcus(directory):
    if not os.path.isdir(directory):
        logging.error(f'The direcotry {directory} do not exist')
    
    os.chdir(directory)
    commandline = 'del /F /S *.dcu > NUL'
    
    try:
         for dcus in directory:
            execute_shell(commandline)
            logger.info(dcus)
    except Exception as e:
        message = f'Fail to delete dcus. Message: {e}'
        logger.error(message) 
        raise AssertionError(message)
