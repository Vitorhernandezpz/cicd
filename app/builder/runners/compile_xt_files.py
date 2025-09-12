import os
import subprocess
import zipfile
from datetime import datetime
from dotenv import load_dotenv
from builder.version_control.gitlab import pull

# Verificar se podemos ter um main diferente para esse projeto.

environment = os.getenv('ENVIRONMENT')
outputbin = os.getenv("OUTPUTBIN")
release_version = os.getenv("RELEASE_VERSION")
build_version = os.getenv("BUILD_VERSION")
full_release = release_version + '.' + build_version
current_date = datetime.now()
year = current_date.strftime("%Y")
month = current_date.strftime("%m")


def use_nvm():
    """Use a especific version of nvm"""
    try:
        subprocess.run("nvm use 16.0.0", shell=True, check=True)
        print(
            "Node.js version 16.0.0 activated successfully."
        )
    except subprocess.CalledProcessError as e:
        print(
            f"Error activating Node.js version 16.0.0: {e}"
        )
    except FileNotFoundError:
        print(
            "The 'nvm' command was not found. Make sure NVM is installed correctly."
        )


def check_directories():
    """Check if directories exist on a especific repo"""
    directories = [
        "C:/XT",
        "C:/XT/src",
        "C:/XT/NODE_MODULES",
        "C:/XT/dist",
        "C:/XT/dist/tmsxt-app",

    ]

    for directory in directories:
        if os.path.exists(directory):
            print(f"The directory {directory} exists.")
        else:
            print(f"The directory {directory} does not exist.")


def create_zip_from_directory():
    load_dotenv()

    output_bin = os.getenv('OUTPUTBIN')
    os.makedirs(output_bin, exist_ok=True)

    if not output_bin:
        print("The OUTPUTBIN variable is not defined in the .env file.")
        return

    source_directory = "C:/XT/dist/tmsxt-app"

    if os.path.exists(source_directory):

        zip_filename = os.path.join(output_bin, "tmsxt-app.zip")

        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:

            for root, _, files in os.walk(source_directory):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, source_directory)
                    zipf.write(file_path, arcname)

        print(f"ZIP file created successfully at {zip_filename}")
    else:
        print(f"The folder {source_directory} does not exist.")


def get_current_date():
    """Grep the today date"""
    todays_dt = datetime.now()

    formatted_date = todays_dt.strftime("%d-%m-%Y")

    return formatted_date


def run_npm_build():
    directory = r"C:/Xt"
    try:
        os.chdir(directory)

        npm_path = r"C:/Program Files/nodejs/npm"
        result = subprocess.run([npm_path, "run", "build"], check=False, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        npm_path = r"C:/Program Files/nodejs/npm"
        result = subprocess.run([npm_path, "run", "build"], check=False, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        if result.returncode == 0:
            print("Build successful!")
            print(result.stdout)
        else:
            print("Build failed!")
            print(result.stderr)
    except FileNotFoundError as e:
        print(f"Error: {e}. Make sure npm is installed and in your PATH.")
    except Exception as e:
        print(f"An error occurred: {e}")


def create_directory(path):
    """Create directory release.build if doesn't exist"""
    os.makedirs(path, exist_ok=True)


def choose_directory():
    """Choose what environment is, then create the directory"""
    if environment != "ENV_PRODUCTION":
        destination_dir = os.getenv("DIRECTORY_HOMOLOGATION")
    else:
        destination_dir = os.getenv("DIRECTORY_PRODUCTION")
    month_year = os.path.join(destination_dir, f"{year}.{month}")
    create_directory(month_year)

    release = os.path.join(month_year, full_release)
    create_directory(release)



def compile_xt():
    choose_directory()
    use_nvm()
    run_npm_build()
    check_directories()
    create_zip_from_directory()