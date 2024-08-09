import os


def validate_basic_infos():
    environment_env = [
        'VERSIONS_HOMOLOGATION',
        'VERSIONS_PRODUCTION',
        'PROJECTS',
        'ENVIRONMENT',
        'BUILD_VERSION',
        'RELEASE_VERSION',
        'GKOFRETEDIR',
        'SENDGRID_API_KEY']
    errors = []
    for env in environment_env:
        value = os.getenv(env)
        if value is None:
            errors.append(f"Environment variable '{env}' not found")
        else:
            print(f"Value of varible '{env}': {value}")

    if errors:
        raise EnvironmentError(" | ".join(errors))

    order_project = os.getenv("PROJECTS")
    if order_project != os.getenv("PROJECTS"):
        raise Exception("Order must be: 'likeon, wfrete4, lib, scf'")


def validate_infos_production_compile():
    validate_basic_infos()
    environment = os.getenv('ENVIRONMENT')
    versions_production = str(os.getenv("VERSIONS_PRODUCTION", "").split(";"))

    if environment != "develop":
        raise Exception("Environment must be DEVELOP")
    if len(versions_production) == 0:
        raise Exception("Version list is empty")


def validade_infos_homologation_compile():
    validate_basic_infos()
    environment = os.getenv("ENVIRONMENT")
    versions_homologation = str(
        os.getenv("VERSIONS_HOMOLOGATION", "").split(";"))

    if environment != "homolog":
        raise Exception("Environment must to be HOMOLOG")

    if len(versions_homologation) == 0:
        raise Exception("Version list is empty")


def validade_infos_eventual_compile():
    validate_basic_infos()
    environment = os.getenv("ENVIRONMENT")

    if environment != "eventual":
        raise Exception("Environment must to be EVENTUAL")
