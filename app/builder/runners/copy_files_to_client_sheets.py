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

    valid_versions = ['682', '683', '685', '686']  # Versões válidas para XT


    for file in os.listdir(outputbin):
        if "Vr" in file:
            version = file.split("Vr")[-1].strip()
            
            if version not in valid_versions:
                logger.info(f"Skipping version Vr{version} for XT, as it's not in the valid XT versions list.")
                continue
            
            version_folder_name = f"Vr{version}" if not file.startswith("Vr") else file
            version_path = os.path.join(outputbin, file)


            if os.path.exists(version_path):

                destination_path = os.path.join(directory_sheets, version_folder_name)
                os.makedirs(destination_path, exist_ok=True)

                logger.info("================== Copying to client spreadsheet directory - DEVELOPER ACCESS ==================")
                copy_destination(version_path, destination_path)


                logger.info("================== Copying to client spreadsheet directory - SUPPORT ACCESS ==================")
                support_destination = os.path.join(directory_support, version_folder_name)
                os.makedirs(support_destination, exist_ok=True)
                copy_destination(version_path, support_destination)
                
                xt_path = os.path.join(destination_path, "XT")
                os.makedirs(xt_path, exist_ok=True)
                logger.info("================== Copying XT files to client spreadsheet directory - DEVELOPER ACCESS ==================")
                copy_xt_files(version_path, xt_path)

                xt_support_path = os.path.join(support_destination, "XT")
                os.makedirs(xt_support_path, exist_ok=True)
                logger.info("==================Copying XT files to client spreadsheet directory - SUPPORT ACCESS==================")
                copy_xt_files(version_path, xt_support_path)

    update_release_file(release_file_path)

    logger.info("Everthing was copy!")


def copy_xt_files(version_path, destination):
    directories = ["DicSQL_DBEX", "DicORACLE_DBEX"]

    for directory in directories:
        source_dir = os.path.join(version_path, directory)
        target_dir = os.path.join(destination, directory)

        if os.path.exists(source_dir):
            shutil.copytree(source_dir, target_dir, dirs_exist_ok=True)
            logger.info(f"Copied XT directory: {source_dir} to {target_dir}")
        else:
            logger.error(f"XT directory does not exist: {source_dir}")

    xt_executable = "PRScf_XT.exe"
    source_exe = os.path.join(version_path, xt_executable)
    target_exe = os.path.join(destination, xt_executable)

    if os.path.exists(source_exe):
        shutil.copy2(source_exe, target_exe)
        logger.info(f"Copied XT executable: {source_exe} to {target_exe}")
    else:
        logger.warning(f"XT executable not found: {source_exe}")


def copy_destination(version_path, destination):
    """Copy executables and dic to the repositorys"""

    dbex_path = os.path.join(destination, "dbex")
    os.makedirs(dbex_path, exist_ok=True)

    directories = ["DicSQL_DBEX", "DicORACLE_DBEX"]

    for directory in directories:
        outputbin_dir = os.path.join(version_path, directory)
        destination_dir = os.path.join(dbex_path, directory)

        if os.path.exists(outputbin_dir):
            shutil.copytree(outputbin_dir, destination_dir, dirs_exist_ok=True)
            logger.info(f"Copied directory: {outputbin_dir} to {destination_dir}")
        else:
            logger.error(f"Directory does not exist: {outputbin_dir}")


    executable = "PRScf.exe"
    origem_executavel = os.path.join(version_path, executable)
    destination_exe = os.path.join(dbex_path, executable)

    if os.path.exists(origem_executavel):
        shutil.copy2(origem_executavel, destination_exe)
        logger.info(f"Copied executable: {origem_executavel} to {destination_exe}")
    else:
        logger.warning(f"Executable not found: {origem_executavel}")

def copy_xt_files(version_path, destination):

    directories = ["DicSQL_DBEX", "DicORACLE_DBEX"] 

    for directory in directories:
        source_dir = os.path.join(version_path, directory)
        target_dir = os.path.join(destination, directory)

        if os.path.exists(source_dir):
            shutil.copytree(source_dir, target_dir, dirs_exist_ok=True)
            logger.info(f"Copied XT directory: {source_dir} to {target_dir}")
        else:
            logger.error(f"XT directory does not exist: {source_dir}")

    xt_executable = "PRScf_XT.exe" 
    source_exe = os.path.join(version_path, xt_executable)
    target_exe = os.path.join(destination, xt_executable)

    if os.path.exists(source_exe):
        shutil.copy2(source_exe, target_exe)
        logger.info(f"Copied XT executable: {source_exe} to {target_exe}")
    else:
        logger.warning(f"XT executable not found: {source_exe}")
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

