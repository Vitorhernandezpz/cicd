import os
import shutil
from dotenv import load_dotenv
from miscelaneous.logger import get_logger

load_dotenv()
logger = get_logger(__name__)


outputbin = os.getenv("OUTPUTBIN")

def copy_to_destination(source, destiny):
    if not os.path.exists(destiny):
        os.makedirs(destiny)
    
    for arquivo in os.listdir(source):
        caminho_arquivo = os.path.join(source, arquivo)
        if os.path.isfile(caminho_arquivo):
            shutil.copy2(caminho_arquivo, os.path.join(destiny, arquivo))

def move_dict_pconv_files_to_qa(version_path):
    """Moves DicORACLE_DBEX and DicSQL_DBEX from pconv_path to DIRECTORY_PCONV"""
    dir_pconv_qa_dest = os.getenv('DIRECTORY_PCONV')
    if not dir_pconv_qa_dest:
        raise ValueError("DIRECTORY_PCONV not configured in .env")
    
    dic_oracle_src = os.path.join(version_path,'pconv' ,'DicORACLE_DBEX')
    dic_sql_src = os.path.join(version_path,'pconv' ,'DicSQL_DBEX')

    dic_oracle_dst = os.path.join(dir_pconv_qa_dest, 'DicORACLE_DBEX')
    dic_sql_dst = os.path.join(dir_pconv_qa_dest, 'DicSQL_DBEX')

    copy_to_destination(dic_oracle_src, dic_oracle_dst)
    logger.info(f"Copied DicORACLE_DBEX from {dic_oracle_src} to {dic_oracle_dst}")
    copy_to_destination(dic_sql_src, dic_sql_dst)
    logger.info(f"Copied DicSQL_DBEX from {dic_sql_src} to {dic_sql_dst}")
    
def move_dict_pconv_files(version):
    version_formatted = f'Vr{version}'
    path_pconv_folder = os.path.join(outputbin, version_formatted, 'pconv')
    dic_oracle_src = os.path.join(path_pconv_folder, 'Vr562','DicORACLE_DBEX', 'DicConversor')
    dic_sql_src = os.path.join(path_pconv_folder, 'Vr562','DicSQL_DBEX', 'DicConversor')

    dic_oracle_dst = os.path.join(path_pconv_folder, 'DicORACLE_DBEX')
    dic_sql_dst = os.path.join(path_pconv_folder, 'DicSQL_DBEX')

    copy_to_destination(dic_oracle_src, dic_oracle_dst)
    logger.info(f"Copied DicORACLE_DBEX from {dic_oracle_src} to {dic_oracle_dst}")
    copy_to_destination(dic_sql_src, dic_sql_dst)
    logger.info(f"Copied DicSQL_DBEX from {dic_sql_src} to {dic_sql_dst}")

    # for file_name in os.listdir(path_pconv_folder):
    #     full_path = os.path.join(path_pconv_folder, file_name)

    #     if os.path.isdir(full_path) and file_name == version_formatted:
    #         shutil.rmtree(full_path)  
    

