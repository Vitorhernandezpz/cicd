import paramiko
import os
from dotenv import load_dotenv
from datetime import datetime
import posixpath
import logging

logger = logging.getLogger(__name__)

logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S')

load_dotenv()

release_version = os.getenv("RELEASE_VERSION")
build_version = os.getenv("BUILD_VERSION")
full_release = release_version + '.' + build_version
now = datetime.now()
year = str(now.year)
month = f"{now.month:02d}"


class SFTPGko:
    def __init__(self, hostname, port, username, password):
        self.hostname = hostname
        self.port = port
        self.username = username
        self.password = password
        self.transport = None
        self.sftp = None

    def connect(self):
        try:
            self.transport = paramiko.Transport(
                (self.hostname, self.port)
            )
            self.transport.connect(
                username=self.username, password=self.password
            )

            self.sftp = paramiko.SFTPClient.from_transport(self.transport)
            logger.info(f"Connected to the server {self.hostname} successfully!")
        except Exception as e:
            logger.error(f"Error connecting to the SFTP server: {e}")

    def disconnect(self):
        if self.sftp:
            self.sftp.close()
            logger.info("SFTP connection closed.")
        if self.transport:
            self.transport.close()
            logger.info("SSH transport closed.")

    def create_remote_dir(self, remote_path):
        try:
            try:
                self.sftp.stat(remote_path)
            except FileNotFoundError:

                logger.info(f"Creating remote directory: {remote_path}")
                self.sftp.mkdir(remote_path)
            except Exception as e:
                logger.error(f"Error checking remote directory: {e}")
                return
        except Exception as e:
            logger.error(f"Error creating remote directory: {e}")

    @staticmethod
    def get_dynamic_directories():
        if full_release is None:
            raise ValueError("ERROR: The environment variable RELEASE e BUILD is not set!")

        local_dir = f"{os.getenv("DIRECTORY_PRODUCTION")}\\{year}.{month}\\{full_release}"

        if not os.path.isdir(local_dir):
            logger.warning(f"Warning: Local directory {local_dir} does not exist.")

        return local_dir


    def upload_version_files(self, local_dir, remote_dir_base, versions):
        try:
            self.create_remote_dir(remote_dir_base)
            
            for version in versions:
                version_dir = os.path.join(local_dir, f"Vr{version}")

                if not os.path.isdir(version_dir):
                    logger.info(f"Version directory {version_dir} does not exist.")
                    continue

                files_to_upload = [
                    f"gko_oracle_vr{version}.zip",
                    f"gko_sql_vr{version}.zip"
                ]

                for file_name in files_to_upload:
                    formatted_version = f"{version // 100}.{version % 100:02d}"
                    local_file_path = os.path.join(version_dir, file_name)
                    if os.path.isfile(local_file_path):
                        if "gko_oracle" in file_name:
                            remote_file_name = f"scf_win_{formatted_version}_{release_version}_{build_version}_oracle.zip"
                        elif "gko_sql" in file_name:
                                remote_file_name = f"scf_win_{formatted_version}_{release_version}_{build_version}_ms-sql.zip"

                        remote_file_path = posixpath.join(remote_dir_base, remote_file_name)
                        logger.info(f"Uploading {local_file_path} to {remote_file_path}")

                        self.sftp.put(local_file_path, remote_file_path)
                        logger.info(f"File {file_name} uploaded successfully.")
                    else:
                        logger.info(f"File {file_name} does not exist in {version_dir}.")
        except Exception as e:
            logger.info(f"Error was found: {e}")


if __name__ == "__main__":
    hostname = os.getenv("SFTP_HOST")
    port = int(os.getenv("SFTP_PORT", 22))
    username = os.getenv("SFTP_USERNAME")
    password = os.getenv("SFTP_PASSWORD")
    directory_production = f"{os.getenv("DIRECTORY_PRODUCTION")}\\{year}.{month}\\{full_release}"

    if not all([hostname, username, password, directory_production]):
        logger.error("Error: Environment variables are not set correctly.")
    else:
        sftp_client = SFTPGko(hostname, port, username, password)
        sftp_client.connect()

        remote_base_dir = f"/protegido/{release_version}_{build_version}"
        sftp_client.create_remote_dir("/protegido")
        sftp_client.create_remote_dir(remote_base_dir)

        local_dir = sftp_client.get_dynamic_directories()
        versions_to_upload = [682, 683, 684, 685]


        sftp_client.upload_version_files(local_dir, remote_base_dir, versions_to_upload)
        sftp_client.disconnect()
