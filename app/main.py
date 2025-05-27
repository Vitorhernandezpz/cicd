from dotenv import load_dotenv
import os
import argparse
from builder.setup.validate_settings import (
    ENV_EVENTUAL,
    ENV_HOMOLOG,
    ENV_PRODUCTION,
    validate_basic_infos,
    validade_infos_homologation_compile,
    validate_infos_production_compile,
    validade_infos_eventual_compile)
from builder.version_control.gitlab import (
    clone,
    checkout,
    pull,
    restore,
    log
)
from builder.runners.digital_signature import (
    list_exe_and_sign,
    outputbin,
)

from builder.setup.delphi import check_delphi_files
from builder.runners.delphi import compile_delphi
from builder.runners.dictionary import create_dictionary
from builder.runners.digital_signature import  list_exe_and_sign
from builder.runners.zip_files import zip_folder
from builder.runners.copy_files_and_exe import (
    copy_zip_files,
    copy_qa_files,
    environment,

)
from builder.runners.copy_files_to_client_sheets import	(
    copy_clients_sheets,
    directory_sheets,
    directory_support,
    release_file_path_sheets,
    release_file_path_support

    
)

from builder.runners.delete_all_files import (
    delete_all_files,
)

from builder.runners.compile_xt_files import (
    compile_xt,
)

from miscelaneous.delete_zipfiles import (
    delete_zip_files,
)


STEP_01_VALIDATE_SETTINGS = 'validate_settings'
STEP_02_GITLAB_OPERATIONS = 'gitlab_operations'
STEP_03_DELPHI_SETUP = 'delphi_setup'
STEP_04_DELPHI_RUN = 'delphi_run'
STEP_05_CREATE_DICTONARY = 'create_dictonary'
STEP_06_DIGITAL_SIGNATURE = 'digital_signature'
STEP_07_ZIP_FILES = 'zip_files'
STEP_08_COPY_FILES = 'copy_files'
STEP_09_COPY_CLIENT_SHEETS = 'copy_client_sheets'
STEP_10_FILES_TMSXT_APP= 'files_tmsxt_app'
STEP_11_DELETE_ZIP_FILES = 'delete_zip_files'
STEP_12_DELETE_ALL_FILES = 'delete_all_files'
STEP_13_COPY_QA_FILES = 'copy_qa_files'

load_dotenv()



def validate_settings():
    """Function validate if env are define"""
    validate_basic_infos()

    if os.getenv('ENVIRONMENT') == ENV_HOMOLOG:
        validade_infos_homologation_compile()

    if os.getenv('ENVIRONMENT') == ENV_EVENTUAL:
        validade_infos_eventual_compile()

    if os.getenv('ENVIRONMENT') == ENV_PRODUCTION:
        validate_infos_production_compile()


def gitlab_operations():
    """Function that runs git"""
    clone()
    restore()
    checkout()
    pull()
    log()


def delphi_setup():
    """Function that evaluates delphi environment variable files"""
    check_delphi_files()

def delphi_run():
    """Function that runs delphi files"""
    compile_delphi()



if __name__ == '__main__':
    parser = argparse.ArgumentParser()

    parser.add_argument("-e",
                        "--environment",
                        type=str,
                        help="Environment to build",
                        choices=[ENV_HOMOLOG, ENV_PRODUCTION, ENV_EVENTUAL],
                        required=True)

    parser.add_argument("-s",
                        "--step",
                        type=str,
                        help="Step to run",
                        choices=[STEP_01_VALIDATE_SETTINGS,
                                 STEP_02_GITLAB_OPERATIONS,
                                 STEP_03_DELPHI_SETUP,
                                 STEP_04_DELPHI_RUN,
                                 STEP_05_CREATE_DICTONARY,
                                 STEP_06_DIGITAL_SIGNATURE,
                                 STEP_07_ZIP_FILES,
                                 STEP_08_COPY_FILES,
                                 STEP_09_COPY_CLIENT_SHEETS,
                                 STEP_10_FILES_TMSXT_APP,
                                 STEP_11_DELETE_ZIP_FILES,
                                 STEP_12_DELETE_ALL_FILES,
                                 STEP_13_COPY_QA_FILES,
                                 ],
                        required=True)
    args = parser.parse_args()

    os.environ['ENVIRONMENT'] = args.environment

    if args.step == STEP_01_VALIDATE_SETTINGS:
        validate_settings()

    if args.step == STEP_02_GITLAB_OPERATIONS:
        gitlab_operations()

    if args.step == STEP_03_DELPHI_SETUP:
        delphi_setup()

    if args.step == STEP_04_DELPHI_RUN:
        delphi_run()

    if args.step == STEP_05_CREATE_DICTONARY:
        create_dictionary()

    if args.step == STEP_06_DIGITAL_SIGNATURE:
        list_exe_and_sign(outputbin)

    if args.step == STEP_07_ZIP_FILES:
        zip_folder()

    if args.step == STEP_08_COPY_FILES:
        copy_zip_files()

    if args.step == STEP_09_COPY_CLIENT_SHEETS:
        copy_clients_sheets(outputbin, directory_sheets, directory_support, release_file_path_sheets, release_file_path_support)

    if args.step == STEP_10_FILES_TMSXT_APP:
        compile_xt()

    if args.step == STEP_11_DELETE_ZIP_FILES:
        delete_zip_files()

    if args.step == STEP_12_DELETE_ALL_FILES:
        delete_all_files()
        
    if args.step == STEP_13_COPY_QA_FILES:
        copy_qa_files(outputbin, environment)   

