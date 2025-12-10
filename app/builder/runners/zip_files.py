import os
import zipfile
import re
import glob
import shutil
from miscelaneous.logger import get_logger
from dotenv import load_dotenv


load_dotenv()
logger = get_logger(__name__)


outputbin = os.getenv("OUTPUTBIN")
valid_versions_xt = ['682', '683', '685', '686','701']
valid_versions_pconv = os.getenv("VERSIONS_PCONV")

def rename_prscf_files(folder_path):
    for file in os.listdir(folder_path):
        logger.info(f'Processing file: {file}')
        match = re.match(r'^(PrSCF\d{3})_DXE_DBEX\.exe$', file)
        if match:
            new_name = 'PRScf' + os.path.splitext(file)[1]
            old_file_path = os.path.join(folder_path, file)
            new_file_path = os.path.join(folder_path, new_name)
            if os.path.isfile(new_file_path):
                os.remove(new_file_path)
            os.rename(old_file_path, new_file_path)
            logger.info(f'Renamed: {file} to {new_name}')

        match_xt = re.match(r'^(PrSCF\d{3})_DXE_DBEX_XT\.exe$', file)
        if match_xt:
            new_name = 'PRScf_XT' + os.path.splitext(file)[1]
            old_file_path = os.path.join(folder_path, file)
            new_file_path = os.path.join(folder_path, new_name)
            if os.path.isfile(new_file_path):
                os.remove(new_file_path)
            os.rename(old_file_path, new_file_path)
            logger.info(f'Renamed: {file} to {new_name}')
        
def rename_pconv_or_pmigracao_files(dir_path_exe):
    for file in os.listdir(dir_path_exe):
        logger.info(f'Processing file: {file}')
        
        # Renomeia executáveis PCONV
        match_pconv = re.match(r'^(PConv\d{3})_DXE_DBEX\.exe$', file)
        if match_pconv:
            new_name = f'{match_pconv.group(1)}.exe'
            old_file_path = os.path.join(dir_path_exe, file)
            new_file_path = os.path.join(dir_path_exe, new_name)
            if os.path.isfile(new_file_path):
                os.remove(new_file_path)
            os.rename(old_file_path, new_file_path)
            logger.info(f'Renamed PCONV: {file} to {new_name}')
            
        # Renomeia executáveis PMigração
        match_pmigracao = re.match(r'^(PMigracao)DBEX.exe$', file)
        if match_pmigracao:
            new_name = 'PMigracao.exe'
            old_file_path = os.path.join(dir_path_exe, file)
            new_file_path = os.path.join(dir_path_exe, new_name)
            if os.path.isfile(new_file_path):
                os.remove(new_file_path)
            os.rename(old_file_path, new_file_path)
            logger.info(f'Renamed PMigração: {file} to {new_name}')



def list_files(folder_path):

    return {
        "DICSQL": os.path.isdir(os.path.join(folder_path, "DicSQL_DBEX")),
        "PRSCF": os.path.isfile(os.path.join(folder_path, "PRScf.exe")),
        "WSGKO": os.path.isfile(os.path.join(folder_path, "WSGKO.dll")),
        "PrWebServiceCalcFrete": os.path.isfile(os.path.join(folder_path, "PrWebServiceCalcFrete.dll")),
        "DICORA": os.path.isdir(os.path.join(folder_path, "DicORACLE_DBEX"))
    }


def zip_directory(zip_file_path, dir_dict_path):
    with zipfile.ZipFile(zip_file_path, 'w') as zipf:
        for root_dir, _, files in os.walk(dir_dict_path):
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


# FOLDER XT
def zip_xt_files(zip_file_path, folder_path, dir_name):  
    dir_path = os.path.join(folder_path, dir_name)
    zip_directory(zip_file_path, dir_path)

    file_name = "PRScf_XT.exe"
    file_path = os.path.join(folder_path, file_name)
    if os.path.isfile(file_path):
        with zipfile.ZipFile(zip_file_path, 'a') as zipf:
            zipf.write(file_path, arcname=file_name)


    def add_xtfiles(zip_file_path):
        xtfiles_path = os.getenv("XTFILES")
        dir = os.path.basename(xtfiles_path)

        with zipfile.ZipFile(zip_file_path, 'a') as zipf:
            for root, _, files in os.walk(xtfiles_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.join(dir, os.path.relpath(file_path, start=xtfiles_path))
                    zipf.write(file_path, arcname)
    add_xtfiles(zip_file_path)




# FOLDER API
def zip_api_dic_exe(zip_file_path, folder_path, dir_name):
    dir_path = os.path.join(folder_path, dir_name)
    zip_directory(zip_file_path, dir_path)

    file_names = ["PRScf.exe", "WSGKO.dll"]


    with zipfile.ZipFile(zip_file_path, 'a') as zipf:

        for file_name in file_names:
            file_path = os.path.join(folder_path, file_name)
            if os.path.isfile(file_path):
                zipf.write(file_path, arcname=file_name)

        for file_name in os.listdir(folder_path):
            if file_name.startswith("SCF_WIN_SRV_Vr") and os.path.isfile(os.path.join(folder_path, file_name)):
                file_path = os.path.join(folder_path, file_name)
                zipf.write(file_path, arcname=file_name)
                
def zip_api_simul_dic_exe(zip_file_path, folder_path, dir_name):
    dir_path = os.path.join(folder_path, dir_name)
    zip_directory(zip_file_path, dir_path)

    file_names = ["PrWebServiceCalcFrete.dll"]

    with zipfile.ZipFile(zip_file_path, 'a') as zipf:

        for file_name in file_names:
            file_path = os.path.join(folder_path, file_name)
            if os.path.isfile(file_path):
                zipf.write(file_path, arcname=file_name)

def zip_pconv_dic_exe(zip_file_path, folder_path_pconv_src, dir_name, version):
    dict_dir_path = os.path.join(folder_path_pconv_src, dir_name)
    zip_directory(zip_file_path, dict_dir_path)

    file_names = [f"PConv{version[2:]}.exe", "dbexpoda40.dll"]

    with zipfile.ZipFile(zip_file_path, 'a') as zipf:
        for file_name in file_names:
            file_path = os.path.join(folder_path_pconv_src, file_name)
            if os.path.isfile(file_path):
                zipf.write(file_path, arcname=file_name)
          

def create_folder(folder_path):

    expected_files = list_files(folder_path)
    missing_files = [name for name, exists in expected_files.items() if not exists]

    if missing_files:
        logger.warning(f"Files or directory missigin in {folder_path}:")
        for file in missing_files:
            logger.warning(f"  - {file}")
        return


    # ZIP_SQL
    zip_file_path_sql = os.path.join(folder_path, f"API_SQL_{os.path.basename(folder_path)}.zip")
    zip_api_dic_exe(zip_file_path_sql, folder_path, "DicSQL_DBEX")
    logger.info(f"Created: {zip_file_path_sql}")
    
    zip_file_path_sql = os.path.join(folder_path, f"API_SIMUL_SQL_{os.path.basename(folder_path)}.zip")
    zip_api_simul_dic_exe(zip_file_path_sql, folder_path, "DicSQL_DBEX")
    logger.info(f"Created: {zip_file_path_sql}")
    
    zip_file_path_gko_sql = os.path.join(folder_path, f"GKO_SQL_{os.path.basename(folder_path)}.zip")
    zip_dic_and_exe(zip_file_path_gko_sql, folder_path, "DicSQL_DBEX")
    logger.info(f"Created: {zip_file_path_gko_sql}")

    folder_version = os.path.basename(folder_path)[-3:]
    if folder_version in valid_versions_xt:
        zip_file_path_xt_sql = os.path.join(folder_path, f"GKO_XT_SQL_{os.path.basename(folder_path)}.zip")
        zip_xt_files(zip_file_path_xt_sql, folder_path, "DicSQL_DBEX")

        logger.info(f"Created: {zip_file_path_xt_sql}")


    # ZIP_ORACLE
    zip_file_path_oracle = os.path.join(folder_path, f"API_ORA_{os.path.basename(folder_path)}.zip")
    zip_api_dic_exe(zip_file_path_oracle, folder_path, "DicORACLE_DBEX")
    logger.info(f"Created: {zip_file_path_oracle}")
    
    zip_file_path_oracle = os.path.join(folder_path, f"API_SIMUL_ORA_{os.path.basename(folder_path)}.zip")
    zip_api_simul_dic_exe(zip_file_path_oracle, folder_path, "DicORACLE_DBEX")
    logger.info(f"Created: {zip_file_path_oracle}")
    
    zip_file_path_gko_oracle = os.path.join(folder_path, f"GKO_ORACLE_{os.path.basename(folder_path)}.zip")
    zip_dic_and_exe(zip_file_path_gko_oracle, folder_path, "DicORACLE_DBEX")
    logger.info(f"Created: {zip_file_path_gko_oracle}")

    if folder_version in valid_versions_xt:
        zip_file_path_xt_oracle = os.path.join(folder_path, f"GKO_XT_ORACLE_{os.path.basename(folder_path)}.zip")
        zip_xt_files(zip_file_path_xt_oracle, folder_path, "DicORACLE_DBEX")
        
        logger.info(f"Created: {zip_file_path_xt_oracle}")

def create_folder_pconv(folder_path,version):

    if version[2:] in valid_versions_pconv:
        folder_path_pconv_src = os.path.join(folder_path)
        zip_file_path_pconv_sql = os.path.join(folder_path_pconv_src,f"PCONV_{version[2:]}_SQL.zip")
        zip_pconv_dic_exe(zip_file_path_pconv_sql,folder_path_pconv_src,"DicSQL_DBEX",version)
        logger.info(f"Created: {zip_file_path_pconv_sql}")

    if version[2:] in valid_versions_pconv:
        folder_path_pconv_src = os.path.join(folder_path)
        zip_file_path_pconv_oracle = os.path.join(folder_path_pconv_src,f"PCONV_{version[2:]}_ORACLE.zip")
        zip_pconv_dic_exe(zip_file_path_pconv_oracle,folder_path_pconv_src,"DicORACLE_DBEX",version)
        logger.info(f"Created: {zip_file_path_pconv_oracle}")

def zip_gf_folder():
    for root, dirs, _ in os.walk(outputbin):
        for dir_vr_name in dirs:
            if "Vr" in dir_vr_name:
                folder_path = os.path.join(root, dir_vr_name)
                rename_prscf_files(folder_path)
                create_folder(folder_path)
                
def zip_pconv_folder():
    for root, dirs, _ in os.walk(outputbin):
        for dir_vr_name in dirs:
            if "Vr" in dir_vr_name:
                if dir_vr_name[2:] in valid_versions_pconv:
                    folder_path = os.path.join(root, dir_vr_name,'pconv')
                    rename_pconv_or_pmigracao_files(folder_path)
                    create_folder_pconv(folder_path,dir_vr_name)
        break


