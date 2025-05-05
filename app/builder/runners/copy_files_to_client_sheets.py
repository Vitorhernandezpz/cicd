import os
import shutil
from dotenv import load_dotenv
from miscelaneous.logger import get_logger

load_dotenv()
logger = get_logger(__name__)

outputbin = os.getenv("OUTPUTBIN")
directory_sheets = os.getenv("DIRECTORY_SHEETS")
release_file_path = os.getenv("RELEASE_TST")
directory_support = os.getenv("DIRECTORY_SUPPORT")


def copy_clients_sheets(outputbin, directory_sheets, directory_support, release_file_path):
    """Function copy exe and dic to our repository :S and suport directory too """

    for file in os.listdir(outputbin):
        if "Vr" in file:
            version = file.split("Vr")[-1].strip()
            version_path = os.path.join(outputbin, file)


            if os.path.exists(version_path):

                logger.info("Copying to client spreadsheet directory - DEVELOPER ACCESS")
                copy_destination(version_path, directory_sheets, version)

                logger.info("Copying to client spreadsheet directory - SUPPORT ACCESS")
                copy_destination(version_path, directory_support, version)

    update_release_file(release_file_path)

    logger.info("Everthing was copy!")



def copy_destination(version_path, destination, version):
    """Copy executables and dic to the repositorys"""

    directories = ["DicSQL_DBEX", "DicORACLE_DBEX"]

    for directory in directories:
        outputbin_dir = os.path.join(version_path, directory)
        destination_dir = os.path.join(destination, f"vr{version}", directory)


        os.makedirs(os.path.dirname(destination_dir), exist_ok=True)


        if os.path.exists(outputbin_dir):
            shutil.copytree(outputbin_dir, destination_dir, dirs_exist_ok=True)
            logger.info(f"Copied directory: {outputbin_dir} to {destination_dir}")
        else:
            logger.error(f"Directory does not exist: {outputbin_dir}")


    executable = "PRScf.exe"
    origem_executavel = os.path.join(version_path, executable)
    destination_exe = os.path.join(destination, f"vr{version}", executable)

    if os.path.exists(origem_executavel):
        shutil.copy2(origem_executavel, destination_exe)
        logger.info(f"Copied executable: {origem_executavel} to {destination_exe}")
    else:
        logger.warning(f"Executable not found: {origem_executavel}")


def update_release_file(release_file_path):
    """Updates release.tst file to increment a release.build of today"""

    if os.path.exists(release_file_path):
        with open(release_file_path, 'r') as file:
            current_version = file.read().strip()
            logger.info(f"Current version in release.tst: {current_version}")

        major, minor = current_version.split('.')
        new_minor = int(minor) + 1
        new_version = f"{major}.{new_minor}"

        with open(release_file_path, 'w') as file:
            file.write(new_version)
            logger.info(f"Updated version in release.tst to: {new_version}")
    else:
        logger.error(f"release.tst not found at: {release_file_path}")

