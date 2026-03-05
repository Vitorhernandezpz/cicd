import os
from miscelaneous.logger import get_logger

ENV_HOMOLOG = 'homolog'
ENV_PRODUCTION = 'develop'
ENV_OFICIAL_HOTFIX = 'master'
ENV_EVENTUAL = 'eventual'
ENV_MASTER = 'master'


logger = get_logger(__file__)

def validate_basic_infos():
    logger.info('Validating basic infos')
    environment_env = [
        'VERSIONS_HOMOLOGATION',
        'VERSIONS_PRODUCTION',
        'VERSION_HOTFIX',
        'PROJECTS',
        'PROJECTS_TOKENS',
        'ENVIRONMENT',
        'BUILD_VERSION',
        'RELEASE_VERSION',
        'GKOFRETEDIR',
        'OUTPUTBIN',
        'SENDGRID_API_KEY',
        'DIRECTORY_HOMOLOGATION',
        'DIRECTORY_PRODUCTION',
        'DIRECTORY_QA_HOMOLOG',
        'DIRECTORY_QA_PROD',
        'DIRECTORY_SHEETS',
        'DIRECTORY_SUPPORT',
        'RELEASE_TST',
        'LAST_QUARTER',
        'XTFILES',
        'PATH_DICTIONARY',
        'LIBRARY_PATH',
        'PACKAGE_OUTPUT_DIRECTORY',
        'DCPOUTPUT_DIRECTORY',
        'BROWSING_PATH',
        'UNIT_SCOPE_NAMES',
        'DEBUG_DCU_PATH',
        'HPP_OUTPUT_DIRECTORY',
        'DRIVER_NAME_ORA',
        'DRIVER_NAME_SQL',
        'SIGNTOOL_PATH',
        'CERTIFICATE_PATH',
        'CERTIFICATE_PASSWORD',
        'TIMESTAM_URL',
        'SFTP_HOST',
        'SFTP_PORT',
        'SERVER_PUBLIC_KEY_HASH',
        'SFTP_USERNAME',
        'SFTP_PASSWORD',
        'BASE_OUTPUTBIN',
        'JENKINS_API_USER',
        'JENKINS_API_TOKEN',
        'DIRECTORY_PCONV_QA_HOMOLOG',
        'VERSIONS_PCONV',
        'DIRECTORY_PCONV_QA_PROD',
        'SQLALCHEMY_DATABASE_URI',
        'DIRECTORY_OFICIAL',
        'RELEASE_PCONV',
        'PROJECTS_GKOPLUS',
        'PROJECTS_TOKENS_GKOPLUS',
        'PROJECTS_GKOPLF',
        'PROJECTS_TOKENS_GKOPLF',
        'GIT_BASH_PATH',
        'CLOC_PATH',
        'CLOC_CSV_OUTPUT_PATH',
        ]
    errors = []
    for env in environment_env:
        value = os.getenv(env, '')
        if value == '':
            errors.append(f"Environment variable '{env}' not found/defined")

    if errors:
        raise EnvironmentError(" | ".join(errors))

    order_project = os.getenv("PROJECTS")
    if order_project != os.getenv("PROJECTS"):
        raise Exception("Order must be: 'likeon, wfrete4, lib, scf, util'")

    if len(str(os.getenv("PROJECTS")).split(',')) != len(str(os.getenv("PROJECTS_TOKENS")).split(',')):
        raise Exception("Projects tokens doesn't match with number of projects")



def validate_infos_production_compile():
    validate_basic_infos()
    logger.info('Validating production_compile infos')
    environment = os.getenv('ENVIRONMENT')
    versions_production = str(os.getenv("VERSIONS_PRODUCTION", "").split(";"))

    if environment != ENV_PRODUCTION:
        raise Exception(f"Environment must be '{ENV_PRODUCTION}'")
    if len(versions_production) == 0:
        raise Exception("Version list is empty")


def validade_infos_homologation_compile():
    validate_basic_infos()
    logger.info('Validating homologation_compile infos')
    environment = os.getenv("ENVIRONMENT")
    versions_homologation = str(
        os.getenv("VERSIONS_HOMOLOGATION", "").split(";"))

    if environment != ENV_HOMOLOG:
        raise Exception(f"Environment must to be '{ENV_HOMOLOG}'")

    if len(versions_homologation) == 0:
        raise Exception("Version list is empty")


def validade_infos_eventual_compile():
    validate_basic_infos()
    logger.info('Validating eventual_compile infos')
    environment = os.getenv("ENVIRONMENT")

    if environment != ENV_EVENTUAL:
        raise Exception(f"Environment must to be '{ENV_EVENTUAL}'")


def validade_infos_oficial_hotfix_compile():
    validate_basic_infos()
    logger.info('Validating eventual_compile infos')
    environment = os.getenv("ENVIRONMENT")

    if environment != ENV_OFICIAL_HOTFIX:
        raise Exception(f"Environment must to be '{ENV_OFICIAL_HOTFIX}'")
