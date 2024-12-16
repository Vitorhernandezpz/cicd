import os
import shutil
import argparse
from dotenv import load_dotenv, set_key

env_file_path = '.env'
backup_file_path = '.env.bak'
var_name = "BUILD_VERSION"


"""
The purpose of this script is to create a backup of the `.env` file
when running a hotfix, ensuring that it does not interfere with
the build sequence for the staging environment.
"""

def build_production():

    build = int(os.getenv("BUILD_VERSION", 1))
    build = build * 10
    set_key('.env', 'BUILD', str(build))


def backup_env_file(env_file_path, backup_file_path):

    if not os.path.exists(env_file_path):
        raise FileNotFoundError(f"The file {env_file_path} does not exist.")

    shutil.copy(env_file_path, backup_file_path)
    print(f"Backup of {env_file_path} created at {backup_file_path}")



def restore_env_file(env_file_path, backup_file_path):

    if not os.path.exists(backup_file_path):
        raise FileNotFoundError(f"The backup file {backup_file_path} does not exist.")

    shutil.copy(backup_file_path, env_file_path)
    print(f"File {env_file_path} restored from backup.")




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
            print(f"Build version incremented: {key} is now {new_value}")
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


if __name__ == "__main__":
    main()


