import os
import shutil
import argparse
from dotenv import dotenv_values, set_key,load_dotenv
from datetime import datetime
import logging

logging.basicConfig(level=logging.DEBUG,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S')


logger = logging.getLogger(__name__)


env_file_path = '.env'
backup_file_path = '.env.bak'
var_name = "BUILD_VERSION"


"""
The purpose of this script is to create a backup of the `.env` file
when running a hotfix, ensuring that it does not interfere with
the build sequence for the staging environment.
"""

def build_production(env_file_path):

    env_vars = dotenv_values(env_file_path)
    build = int(env_vars.get("BUILD_VERSION", 1))
    build = build * 10
    set_key(env_file_path, "BUILD_VERSION", str(build), quote_mode='never')
    logger.info(f"BUILD_VERSION multiplicado por 10. Novo valor: {build}")


def backup_env_file(env_file_path, backup_file_path):
    """Do backup of envfiles and create a file .env.bak"""

    if not os.path.exists(env_file_path):
        raise FileNotFoundError(f"The file {env_file_path} does not exist.")

    shutil.copy(env_file_path, backup_file_path)
    logger.info(f"Backup of {env_file_path} created at {backup_file_path}")



def restore_env_file(env_file_path, backup_file_path):
    """ Restore env files after pipeline runs"""

    if not os.path.exists(backup_file_path):
        raise FileNotFoundError(f"The backup file {backup_file_path} does not exist.")

    shutil.copy(backup_file_path, env_file_path)
    logger.info(f"File {env_file_path} restored from backup.")



def quarter_check(env_file_path):
    """Check if quarter has changed, and update the release version accordingly."""

    def get_current_quarter():
        """Return the current quarter based on the month."""
        month = datetime.now().month
        if month in [1, 2, 3]:
            return 1
        elif month in [4, 5, 6]:
            return 2
        elif month in [7, 8, 9]:
            return 3
        else:
            return 4

    if not os.path.exists(env_file_path):
        raise FileNotFoundError(f"The file {env_file_path} does not exist.")

    env_variables = dotenv_values(env_file_path)

    current_quarter = get_current_quarter()


    release = int(env_variables.get('RELEASE_VERSION', 0))
    build = int(env_variables.get('BUILD_VERSION', 0))
    last_quarter = int(env_variables.get('LAST_QUARTER', 0))

    logger.debug(f"Current quarter: {current_quarter}, Last quarter: {last_quarter}")

    if last_quarter != current_quarter:
        release += 1  # Incrementar a versão de release
        build = 1  # Resetar o build para 1 (sempre que o trimestre mudar)

        logger.info(f"Quarter changed! Incrementing RELEASE_VERSION to {release}, resetting BUILD_VERSION to 1.")

        with open(env_file_path, 'r') as file:
            lines = file.readlines()

        updated_lines = []
        for line in lines:
            if line.startswith('RELEASE_VERSION='):
                updated_lines.append(f'RELEASE_VERSION={release}\n')
            elif line.startswith('BUILD_VERSION='):
                updated_lines.append(f'BUILD_VERSION={build}\n')
            elif line.startswith('LAST_QUARTER='):
                updated_lines.append(f'LAST_QUARTER={current_quarter}\n')
            else:
                updated_lines.append(line)

        with open(env_file_path, 'w') as file:
            file.writelines(updated_lines)

        logger.info(f"Successfully updated .env with new RELEASE_VERSION and BUILD_VERSION.")
    else:
        logger.info("The quarter has not changed. No updates to RELEASE_VERSION or BUILD_VERSION.")


def update_version_homologation(env_file_path, new_value=685):
    if not os.path.exists(env_file_path):
        raise FileNotFoundError(f"The file {env_file_path} does not exist.")

    with open(env_file_path, "r") as file:
        lines = file.readlines()

    updated_lines = []
    variable_found = False

    for line in lines:
        if line.startswith("VERSIONS_HOMOLOGATION="):
            updated_lines.append(f"VERSIONS_HOMOLOGATION={new_value}\n")
            variable_found = True
            logger.info(f"VERSIONS_HOMOLOGATION atualizado para {new_value}")
        else:
            updated_lines.append(line)

    if not variable_found:
        updated_lines.append(f"VERSIONS_HOMOLOGATION={new_value}\n")
        logger.info(f"VERSIONS_HOMOLOGATION adicionada com valor {new_value}")

    with open(env_file_path, "w") as file:
        file.writelines(updated_lines)


def increment_env_variable(env_file_path, variable_name):
    if not os.path.exists(env_file_path):
        raise FileNotFoundError(f"The file {env_file_path} does not exist.")

    with open(env_file_path, "r") as file:
        lines = file.readlines()

    updated_lines = []
    variable_found = False

    for line in lines:
        if line.startswith(f"{variable_name}="):
            key, value = line.strip().split("=", 1)
            try:
                new_value = int(value) + 1
            except ValueError:
                raise ValueError(f"The value of {variable_name} is not an integer.")

            updated_lines.append(f"{key}={new_value}\n")
            logger.info(f"Build version incremented: {key} is now {new_value}")
            variable_found = True
        else:

            updated_lines.append(line)

    if not variable_found:
        raise KeyError(f"The variable {variable_name} was not found in the .env file.")

    with open(env_file_path, "w") as file:
        file.writelines(updated_lines)




def main():
    parser = argparse.ArgumentParser(description="Manage .env file")


    parser.add_argument('--action', choices=['backup',
                                             'restore',
                                             'increment',
                                             'multiply',
                                             'quarter',
                                             'update_homologation'

                                             ],
                        required=True,
                        help="Action to perform: backup, restore, or increment")

    parser.add_argument('--env_file', default='.env', help="Path to the .env file (default: .env)")
    parser.add_argument('--backup', default='.env.bak', help="Path to the backup file (default: .env.bak)")
    parser.add_argument('--var_name', default='BUILD_VERSION', help="Variável de ambiente a ser incrementada")



    args = parser.parse_args()

    if args.action == 'backup':
        backup_env_file(args.env_file, args.backup)
    elif args.action == 'restore':
        restore_env_file(args.env_file, args.backup)
    elif args.action == 'increment':
        increment_env_variable(args.env_file, args.var_name)
    elif args.action == 'multiply':
        build_production(args.env_file,)
    elif args.action == 'quarter':
        quarter_check(args.env_file)
    elif args.action == 'update_homologation':
        update_version_homologation(args.env_file)


if __name__ == "__main__":
    main()


