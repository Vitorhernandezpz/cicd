import os
import zipfile
from miscelaneous.logger import get_logger
from dotenv import load_dotenv


load_dotenv()
logger = get_logger(__name__)


outputbin = os.getenv("OUTPUTBIN")

def list_files(folder_path):

    return {
        "DICSQL": os.path.isdir(os.path.join(folder_path, "DicSQL_DBEX")),
        "PRSCF": os.path.isfile(os.path.join(folder_path, "PRScf.exe")),
        "WSGKO": os.path.isfile(os.path.join(folder_path, "WSGKO.dll")),
        "DICORA": os.path.isdir(os.path.join(folder_path, "DicORACLE_DBEX"))
    }

def zip_directory(zip_file_path, dir_path):
    with zipfile.ZipFile(zip_file_path, 'w') as zipf:
        for root_dir, _, files in os.walk(dir_path):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arcname = os.path.relpath(file_path, start=os.path.dirname(zip_file_path))
                zipf.write(file_path, arcname)


# FOLDER GKO
def zip_dic_and_exe(zip_file_path, folder_path, dir_name):
    dir_path = os.path.join(folder_path, dir_name)
    zip_directory(zip_file_path, dir_path)

    file_name = "PRScf.exe"
    file_path = os.path.join(folder_path, file_name)
    if os.path.isfile(file_path):
        with zipfile.ZipFile(zip_file_path, 'a') as zipf:
            zipf.write(file_path, arcname=file_name)


# FOLDER API
def zip_api_dic_exe(zip_file_path, folder_path, dir_name):
    dir_path = os.path.join(folder_path, dir_name)
    zip_directory(zip_file_path, dir_path)

    for file_name in ["PRScf.exe", "WSGKO.dll"]:
            file_path = os.path.join(folder_path, file_name)
            with zipfile.ZipFile(zip_file_path, 'a') as zipf:
                zipf.write(file_path, arcname=file_name)


def check_folder(folder_path):

    expected_files = list_files(folder_path)
    missing_files = [name for name, exists in expected_files.items() if not exists]

    if missing_files:
        logger.warning(f"Files or directory missigin in {folder_path}:")
        for file in missing_files:
            logger.warning(f"  - {file}")
        return

    # ZIPSQL
    zip_file_path_sql = os.path.join(folder_path, f"API_SQL_{os.path.basename(folder_path)}.zip")
    zip_api_dic_exe(zip_file_path_sql, folder_path, "DicSQL_DBEX")

    zip_file_path_empresa_sql = os.path.join(folder_path, f"GKO_SQL_{os.path.basename(folder_path)}.zip")
    zip_dic_and_exe(zip_file_path_empresa_sql, folder_path, "DicSQL_DBEX")

    # ZIPORACLE
    zip_file_path_ora = os.path.join(folder_path, f"API_ORA_{os.path.basename(folder_path)}.zip")
    zip_api_dic_exe(zip_file_path_ora, folder_path, "DicORACLE_DBEX")

    zip_file_path_empresa_ora = os.path.join(folder_path, f"GKO_ORACLE_{os.path.basename(folder_path)}.zip")
    zip_dic_and_exe(zip_file_path_empresa_ora, folder_path, "DicORACLE_DBEX")


    logger.info(f"Created: {zip_file_path_ora}")
    logger.info(f"Created: {zip_file_path_sql}")
    logger.info(f"Created: {zip_file_path_empresa_sql}")
    logger.info(f"Created: {zip_file_path_empresa_ora}")


def zip_folder():
    for root, dirs, _ in os.walk(outputbin):
        for dir_name in dirs:
            if "Vr" in dir_name:
                folder_path = os.path.join(root, dir_name)
                check_folder(folder_path)



