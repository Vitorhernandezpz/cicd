import os
import shutil
import argparse
from dotenv import load_dotenv, set_key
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

def build_production():
    """Multiple build * 10 because the number of build production
    is 10x than homologation"""

    build = int(os.getenv("BUILD_VERSION", 1))
    build = build * 10
    set_key('.env', 'BUILD', str(build))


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
    """ Check if quarter change, because we need change
    the release version when we are in another quarter"""

    def get_current_quarter():
        month = datetime.now().month
        if month in [1, 2, 3]:
            return 1
        elif month in [4, 5, 6]:
            return 2
        elif month in [7, 8, 9]:
            return 3
        else:
            return 4

    load_dotenv()

    def save_dotenv(file_path, variables):
        with open(file_path, 'w') as f:
            for key, value in variables.items():
                f.write(f'{key}={value}\n')


    env_variables = load_dotenv(env_file_path)

    current_quarter = get_current_quarter()


    release = int(env_variables.get('RELEASE_VERSION'))
    build = int(env_variables.get('BUILD_VERSION'))
    last_quarter = int(env_variables.get('LAST_QUARTER', '0'))

    if last_quarter != current_quarter:
        release += 1
        build = 1

        env_variables.update({
            'RELEASE_VERSION': str(release),
            'BUILD_VERSION': str(build),
            'LAST_QUARTER': str(current_quarter)
        })

        save_dotenv(env_file_path, env_variables)

        logger.info(f"Quarter changed! RELEASE has been incremented to {release}, BUILD reset to 1.")
    else:
        logger.error("The quarter has not changed. No update necessary.")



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


""" VERIFICAR SE SERÁ UM MAIN A PARTE OU JUNTARÁ COM TODO O PROCESSO """


def main():
    parser = argparse.ArgumentParser(description="Manage .env file")


    parser.add_argument('--action', choices=['backup',
                                             'restore',
                                             'increment',
                                             'multiply'],
                        required=True,
                        help="Action to perform: backup, restore, or increment")

    parser.add_argument('--env_file', default='.env', help="Path to the .env file (default: .env)")
    parser.add_argument('--backup', default='.env.bak', help="Path to the backup file (default: .env.bak)")


    args = parser.parse_args()

    if args.action == 'backup':
        backup_env_file(args.env_file, args.backup)
    elif args.action == 'restore':
        restore_env_file(args.env_file, args.backup)
    elif args.action == 'increment':
        increment_env_variable(args.env_file, args.var_name)
    elif args.action == 'multiply':
        build_production()
    else:
        quarter_check()


if __name__ == "__main__":
    main()


