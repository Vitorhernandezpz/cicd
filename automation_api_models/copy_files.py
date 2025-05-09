import os
import shutil
import zipfile
from datetime import datetime
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)


load_dotenv()

release_version = os.getenv("RELEASE_VERSION")
build_version = os.getenv("BUILD_VERSION")
full_release = release_version + '.' + build_version
now = datetime.now()
year = str(now.year)
month = f"{now.month:02d}"


version = "685"
directory_homologation = f"{os.getenv('DIRECTORY_HOMOLOGATION')}\\{year}.{month}\\{full_release}\\Vr{version}"

def copy_homologation_api(version):
    zip_file_path = os.path.join(directory_homologation, f"API_SQL_Vr{version}.zip")
    destination_dir = r"C:\inetpub\Gko\qa_hml\vr685"


    temp_extract_dir = os.path.join(destination_dir, "temp_extract")
    os.makedirs(temp_extract_dir, exist_ok=True)

    if os.path.exists(zip_file_path):
        logger.info(f"Extraindo {zip_file_path}...")
        with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
            zip_ref.extractall(temp_extract_dir)
        logger.info(f"Arquivos extraídos para {temp_extract_dir}")
    else:
        logger.warning(f"Arquivo ZIP não encontrado: {zip_file_path}")
        return


    api_source_dir = os.path.join(temp_extract_dir)
    api_destination_dir = os.path.join(destination_dir, "API")
    os.makedirs(api_destination_dir, exist_ok=True)

    wsgko_dll = os.path.join(api_source_dir, "WSGKO.dll")
    if os.path.exists(wsgko_dll):
        shutil.copy2(wsgko_dll, api_destination_dir)
        logger.info(f"Copiado WSGKO.dll de {wsgko_dll} para {api_destination_dir}")
    else:
        logger.warning(f"WSGKO.dll não encontrado em {api_source_dir}")



    dic_source_dir = os.path.join(temp_extract_dir, "DicSQL_DBEX")
    dic_destination_dir = os.path.join(destination_dir, "SRV", "Dic")
    os.makedirs(dic_destination_dir, exist_ok=True)

    if os.path.exists(dic_source_dir):
        for file_name in os.listdir(dic_source_dir):
            file_path = os.path.join(dic_source_dir, file_name)
            if os.path.isfile(file_path):
                shutil.copy2(file_path, dic_destination_dir)
                logger.info(f"Arquivo {file_name} copiado para {dic_destination_dir}")
    else:
        logger.error(f"Pasta DIC_SQL_DBEX não encontrada em {temp_extract_dir}")


    srv_destination_folder = os.path.join(destination_dir, "SRV")
    os.makedirs(srv_destination_folder, exist_ok=True)

    old_exe_path = os.path.join(srv_destination_folder, "SCF_WIN_SRV_Vr685_qa_hml.exe")
    new_exe_source = os.path.join(temp_extract_dir, "SCF_WIN_SRV_Vr685.exe")
    new_exe_destination = os.path.join(srv_destination_folder, "SCF_WIN_SRV_Vr685_qa_hml.exe")


    if os.path.exists(old_exe_path):
        os.remove(old_exe_path)
        logger.info(f"Executável antigo removido: {old_exe_path}")


    if os.path.exists(new_exe_source):
        shutil.copy2(new_exe_source, new_exe_destination)
        logger.info(f"Novo executável copiado como: {new_exe_destination}")
    else:
        logger.info("Novo executável SCF_WIN_SRV_Vr685.exe não encontrado no ZIP extraído.")


    shutil.rmtree(temp_extract_dir)
    logger.info("Arquivos temporários removidos.")

