import os
import glob
from dotenv import load_dotenv
from miscelaneous.logger import get_logger

load_dotenv()
logger = get_logger(__name__)


def delete_zip_files():
    outputbin = os.getenv("OUTPUTBIN")

    if not outputbin:
        logger.error("Error: The path folder wasnt define on files .env.")
        return

    if not os.path.isdir(outputbin):
        logger.error(f"Erro: The directory '{outputbin}' doesnt exist.")
        return

    zip_folders = glob.glob(os.path.join(outputbin, '**', '*.zip'), recursive=True)

    if not zip_folders:
        logger.info(f"There's no .zip em '{outputbin}'.")
        return

    for files in zip_folders:
        try:
            os.remove(files)
            logger.info(f"Files {files} successfully deleted files")
        except Exception as e:
            logger.info(f"Error when delete the file {files}: {e}")

