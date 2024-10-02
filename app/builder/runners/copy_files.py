import os
import shutil
from datetime import datetime as dt
from dotenv import load_dotenv
from miscelaneous.logger import get_logger
from builder.setup.validate_settings import (
    ENV_PRODUCTION,
)


load_dotenv()
logger = get_logger(__name__)

environment = os.getenv('ENVIRONMENT')
outputbin = os.getenv("OUTPUTBIN")

release_version = os.getenv("RELEASE_VERSION")
build_version = os.getenv("BUILD_VERSION")


full_release = release_version + '.' + build_version

current_date = dt.now()
year = current_date.strftime("%Y")
month = current_date.strftime("%m")


def copy_zip_files():
    month_year = os.path.join(destination_dir, f"{year}.{month}")
    os.makedirs(month_year, exist_ok=True)

    release = os.path.join(month_year, full_release)
    os.makedirs(release, exist_ok=True)


    for root, _, files in os.walk(outputbin):
        for file in files:
            if file.endswith('.zip'):
                zip_path = os.path.join(root, file)

                if "Vr" in file:
                    version = file.split("Vr")[-1].split('.')[0]
                    version = f"Vr{version}"

                    versions_path = os.path.join(release, version)
                    os.makedirs(versions_path, exist_ok=True)


                    shutil.copy(zip_path, versions_path)
                    logger.info(f"Copy: {zip_path} to {versions_path}")


if environment != ENV_PRODUCTION:
    destination_dir = os.getenv("DIRECTORY_HOMOLOGATION")
    copy_zip_files()
else:
    destination_dir = os.getenv("DIRECTORY_PRODUTION")
    copy_zip_files()


