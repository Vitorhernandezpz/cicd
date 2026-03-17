from dotenv import load_dotenv
import os
import argparse
from builder.setup.validate_settings import (
    ENV_EVENTUAL,
    ENV_HOMOLOG,
    ENV_PRODUCTION,
    ENV_OFICIAL_HOTFIX,
    validate_basic_infos,
    validade_infos_homologation_compile,
    validate_infos_production_compile,
    validade_infos_eventual_compile,
    validade_infos_oficial_hotfix_compile)
from builder.version_control.gitlab import (
    clone,
    checkout,
    create_release_tag,
    pull,
    restore,
    log,
    update_master_from_develop,
    sum_lines_products_gkoplus,
    sum_lines_products_gkoplf
)
from builder.runners.version_manager import (
    get_version_number, get_hotfix_version_number, increment_pconv_release)
from builder.runners.digital_signature import (
    list_exe_and_sign,
    outputbin,
)

from builder.setup.delphi import check_delphi_files
from builder.runners.delphi import (
    compile_pconv_versions_projects_and_pmigracao,
    compile_all_delphi_projects,
    compile_packages,
    compile_qa_project,
    compile_all_projects)
from builder.runners.dictionary import create_dictionary_gfwin, create_dictionary_pconv
from builder.runners.digital_signature import  list_exe_and_sign
from builder.runners.zip_files import zip_gf_folder, zip_pconv_folder
from builder.runners.copy_files_and_exe import (
    copy_zip_files,
    copy_qa_files,
    copy_pconv_and_pmigracao_qa_files,
    copy_pconv_zip_files,
    copy_zip_files_to_official_directory,
    copy_zip_files_to_hotfix_directory,
    environment,

)
from builder.runners.s3_upload import upload_zips_from_directory_production_to_s3
from builder.runners.copy_files_to_client_sheets import	copy_clients_sheets

from builder.runners.delete_all_files import (
    delete_all_files,
)

from builder.runners.compile_xt_files import (
    compile_xt,
)

from miscelaneous.delete_zipfiles import (
    delete_zip_files,
)

from automations.trigger_email_qa import monitor_jobs

STEP_01_VALIDATE_SETTINGS = 'validate_settings'
STEP_02_GITLAB_OPERATIONS = 'gitlab_operations'
STEP_03_DELPHI_SETUP = 'delphi_setup'
STEP_04_DELPHI_RUN = 'delphi_run'
STEP_05_CREATE_DICTONARY_GFWIN = 'create_dictonary'
STEP_06_DIGITAL_SIGNATURE = 'digital_signature'
STEP_07_ZIP_GF_FILES = 'zip_gf_files'
STEP_08_COPY_FILES = 'copy_files'
STEP_09_COPY_CLIENT_SHEETS = 'copy_client_sheets'
STEP_10_FILES_TMSXT_APP= 'files_tmsxt_app'
STEP_11_DELETE_ZIP_FILES = 'delete_zip_files'
STEP_12_DELETE_ALL_FILES = 'delete_all_files'
STEP_13_COPY_QA_FILES = 'copy_qa_files'
STEP_14_COMPILE_DELPHI_PACKAGES = 'compile_packages'
STEP_15_COMPILE_QA_EXE_VERSION = 'compile_qa_exe_version'
STEP_16_COMPILE_ALL_PROJECTS = 'compile_all_projects'
STEP_17_GET_VERSION_NUMBER = 'get_version_number'
STEP_18_GET_HOTFIX_VERSION_NUMBER = 'get_hotfix_version_number'
STEP_19_INCREMENT_PCONV_RELEASE = 'increment_pconv_release'
STEP_20_PCONV_RUN = 'compile_pconv_versions_projects_and_pmigracao'
STEP_21_CREATE_DICTONARY_PCONV = 'create_dictionary_pconv'
STEP_22_COPY_PCONV_AND_PMIGRACAO_QA_FILES = 'copy_pconv_qa_files'
STEP_23_ZIP_PCONV_FILES = 'zip_pconv_files'
STEP_24_COPY_PCONV_ZIP_FILES = 'copy_pconv_zip_files'
STEP_25_TRIGGER_EMAIL_QA =  'monitor_jobs'
STEP_26_FINALIZE_RELEASE = 'finalize_release'
STEP_27_COPY_ZIP_FILES_TO_OFFICIAL_DIRECTORY = 'copy_zip_files_to_official_directory'
STEP_28_COPY_ZIP_FILES_TO_HOTFIX_DIRECTORY = 'copy_zip_files_to_hotfix_directory'
STEP_30_SUM_LINES_PRODUCTS_GKOPLUS = 'sum_lines_products_gkoplus'
STEP_31_SUM_LINES_PRODUCTS_GKOPLF='sum_lines_products_gkoplf'
STEP_32_UPLOAD_ZIPS_TO_S3 = 'upload_zips_to_s3'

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
        
    if os.getenv('ENVIRONMENT') == ENV_OFICIAL_HOTFIX:
        validade_infos_oficial_hotfix_compile()


def gitlab_operations():
    """Function that runs git"""
    clone()
    restore()
    checkout()
    pull()
    log()
    
def finalize_release():
    """Function that finalizes the release by creating tags and updating master branch from develop"""
    restore()
    create_release_tag()
    update_master_from_develop()

def delphi_setup():
    """Function that evaluates delphi environment variable files"""
    check_delphi_files()

def delphi_run():
    """Function that runs delphi files"""
    compile_all_delphi_projects()

def pconv_run():
    """Function that runs pconv files"""
    compile_pconv_versions_projects_and_pmigracao()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()

    parser.add_argument("-e",
                        "--environment",
                        type=str,
                        help="Environment to build",
                        choices=[ENV_HOMOLOG, ENV_PRODUCTION, ENV_EVENTUAL,ENV_OFICIAL_HOTFIX],
                        required=True)

    parser.add_argument("-s",
                        "--step",
                        type=str,
                        help="Step to run",
                        choices=[STEP_01_VALIDATE_SETTINGS,
                                 STEP_02_GITLAB_OPERATIONS,
                                 STEP_03_DELPHI_SETUP,
                                 STEP_04_DELPHI_RUN,
                                 STEP_05_CREATE_DICTONARY_GFWIN,
                                 STEP_06_DIGITAL_SIGNATURE,
                                 STEP_07_ZIP_GF_FILES,
                                 STEP_08_COPY_FILES,
                                 STEP_09_COPY_CLIENT_SHEETS,
                                 STEP_10_FILES_TMSXT_APP,
                                 STEP_11_DELETE_ZIP_FILES,
                                 STEP_12_DELETE_ALL_FILES,
                                 STEP_13_COPY_QA_FILES,
                                 STEP_14_COMPILE_DELPHI_PACKAGES,
                                 STEP_15_COMPILE_QA_EXE_VERSION,
                                 STEP_16_COMPILE_ALL_PROJECTS,
                                 STEP_17_GET_VERSION_NUMBER,
                                 STEP_18_GET_HOTFIX_VERSION_NUMBER,
                                 STEP_19_INCREMENT_PCONV_RELEASE,
                                 STEP_20_PCONV_RUN,
                                 STEP_21_CREATE_DICTONARY_PCONV,
                                 STEP_22_COPY_PCONV_AND_PMIGRACAO_QA_FILES,
                                 STEP_23_ZIP_PCONV_FILES,
                                 STEP_24_COPY_PCONV_ZIP_FILES,
                                 STEP_25_TRIGGER_EMAIL_QA,
                                 STEP_26_FINALIZE_RELEASE,
                                 STEP_27_COPY_ZIP_FILES_TO_OFFICIAL_DIRECTORY,
                                 STEP_28_COPY_ZIP_FILES_TO_HOTFIX_DIRECTORY,
                                 STEP_30_SUM_LINES_PRODUCTS_GKOPLUS,
                                 STEP_31_SUM_LINES_PRODUCTS_GKOPLF,
                                 STEP_32_UPLOAD_ZIPS_TO_S3
                                 ],
                        required=True)
    args = parser.parse_args()

    os.environ['ENVIRONMENT'] = args.environment

    step_actions = {
        STEP_01_VALIDATE_SETTINGS: lambda: validate_settings(),
        STEP_02_GITLAB_OPERATIONS: lambda: gitlab_operations(),
        STEP_03_DELPHI_SETUP: lambda: delphi_setup(),
        STEP_04_DELPHI_RUN: lambda: delphi_run(),
        STEP_05_CREATE_DICTONARY_GFWIN: lambda: create_dictionary_gfwin(),
        STEP_06_DIGITAL_SIGNATURE: lambda: list_exe_and_sign(outputbin),
        STEP_07_ZIP_GF_FILES: lambda: zip_gf_folder(),
        STEP_08_COPY_FILES: lambda: copy_zip_files(),
        STEP_09_COPY_CLIENT_SHEETS: lambda: copy_clients_sheets(),
        STEP_10_FILES_TMSXT_APP: lambda: compile_xt(),
        STEP_11_DELETE_ZIP_FILES: lambda: delete_zip_files(),
        STEP_12_DELETE_ALL_FILES: lambda: delete_all_files(),
        STEP_13_COPY_QA_FILES: lambda: copy_qa_files(),
        STEP_14_COMPILE_DELPHI_PACKAGES: lambda: compile_packages(),
        STEP_15_COMPILE_QA_EXE_VERSION: lambda: compile_qa_project(),
        STEP_16_COMPILE_ALL_PROJECTS: lambda: compile_all_projects(),
        STEP_17_GET_VERSION_NUMBER: lambda: get_version_number(),
        STEP_18_GET_HOTFIX_VERSION_NUMBER: lambda: get_hotfix_version_number(),
        STEP_19_INCREMENT_PCONV_RELEASE: lambda: increment_pconv_release(),
        STEP_20_PCONV_RUN: lambda: compile_pconv_versions_projects_and_pmigracao(),
        STEP_21_CREATE_DICTONARY_PCONV: lambda: create_dictionary_pconv(),
        STEP_22_COPY_PCONV_AND_PMIGRACAO_QA_FILES: lambda: copy_pconv_and_pmigracao_qa_files(),
        STEP_23_ZIP_PCONV_FILES: lambda: zip_pconv_folder(),
        STEP_24_COPY_PCONV_ZIP_FILES: lambda: copy_pconv_zip_files(),
        STEP_25_TRIGGER_EMAIL_QA: lambda: monitor_jobs(),
        STEP_26_FINALIZE_RELEASE: lambda: finalize_release(),
        STEP_27_COPY_ZIP_FILES_TO_OFFICIAL_DIRECTORY: lambda: copy_zip_files_to_official_directory(),
        STEP_28_COPY_ZIP_FILES_TO_HOTFIX_DIRECTORY: lambda: copy_zip_files_to_hotfix_directory(),
        STEP_30_SUM_LINES_PRODUCTS_GKOPLUS: lambda: sum_lines_products_gkoplus(),
        STEP_31_SUM_LINES_PRODUCTS_GKOPLF: lambda: sum_lines_products_gkoplf(),
        STEP_32_UPLOAD_ZIPS_TO_S3: lambda: upload_zips_from_directory_production_to_s3()
    }

    action = step_actions.get(args.step)
    if action:
        action()
    else:
        print(f"Unknow step: {args.step}")
