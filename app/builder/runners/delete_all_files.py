import os
import shutil
from dotenv import load_dotenv
from miscelaneous.logger import get_logger

load_dotenv()
logger = get_logger(__name__)

def delete_all_files():
    path = os.getenv('OUTPUTBIN')

    if path and os.path.exists(path):

        deleted_dirs = []

        for item in os.listdir(path):
            item_path = os.path.join(path, item)

            if os.path.isdir(item_path):
                shutil.rmtree(item_path)
                deleted_dirs.append(item)
        if deleted_dirs:
            logger.info(f"The following folders were deleted from {path}: {', '.join(deleted_dirs)}")
        else:
            logger.info("There were no folders to delete.")
    else:
        logger.error(f"The path {path} does not exist or the environment variable is not set.")

