import os
import logging
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell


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


def delete_dcus():

    path_repositorys = os.getenv('GKOFRETEDIR')
    if path_repositorys is None:
        logging.error("Environment variable 'GKOFRETEDIR' is not set.")
        return
    logging.info(f"GKOFRETEDIR is set to: {path_repositorys}")


    paths_to_delete = [
        os.path.join(path_repositorys, 'fretewin', 'wfrete4', 'fontes'),
        os.path.join(path_repositorys, 'FreteWin', 'WFrete4', 'FontesDLL', 'CalFrete', 'Vr102'),
        os.path.join(path_repositorys, 'LIB', 'lib-win-ws'),
        os.path.join(path_repositorys, 'SCF', 'scf-win-srv'),

    ]

    paths_to_delete = [path if path.endswith('\\') else path + '\\' for path in paths_to_delete]

    for path in paths_to_delete:
        logging.info(f"Path to delete .dcu files: {path}")

    commandline = 'del /F /S *.dcu > NUL'

    try:
        for path in paths_to_delete:
            if os.path.isdir(path):
                logging.info(f"Executing deletion in directory: {path}")
                os.chdir(path)

                execute_shell(commandline, shell=True, cwd=path)
                logging.info(f"Finished deleting .dcu files in {path}")

            else:
                logging.warning(f"The directory {path} does not exist. Skipping.")

    except Exception as e:
        message = f'Failed to delete .dcu files. Message: {e}'
        logging.error(message)
        raise AssertionError(message)