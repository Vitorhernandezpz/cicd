import paramiko
import os
from dotenv import load_dotenv
import datetime
# from miscelaneous.logger import get_logger

# logger = get_logger(__file__)

load_dotenv()

release_version = os.getenv("RELEASE_VERSION")
build_version = os.getenv("BUILD_VERSION")
full_release = release_version + '.' + build_version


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
            print(f"Connected to the server {self.hostname} successfully!")
        except Exception as e:
            print(f"Error connecting to the SFTP server: {e}")

    def disconnect(self):
        if self.sftp:
            self.sftp.close()
            print("SFTP connection closed.")
        if self.transport:
            self.transport.close()
            print("SSH transport closed.")

    def create_remote_dir(self, remote_path):
        try:
            try:
                self.sftp.stat(remote_path)
            except FileNotFoundError:

                print(f"Creating remote directory: {remote_path}")
                self.sftp.mkdir(remote_path)
            except Exception as e:
                print(f"Error checking remote directory: {e}")
                return
        except Exception as e:
            print(f"Error creating remote directory: {e}")

    def get_dynamic_directories():
        current_date = datetime.now()
        mes_ano = current_date.strftime("%m.%Y")
        if full_release is None:
            raise ValueError("ERROR: The environment variable RELEASE e BUILD is not set!")

        local_dir = os.path.join(os.getenv("DIRECTORY_PRODUCTION", "/path/to/production"), mes_ano, f"release.build={full_release}")

        if not os.path.isdir(local_dir):
            print(f"Warning: Local directory {local_dir} does not exist.")

        return local_dir


    def upload_version_files(self, local_dir, remote_dir_base, versions):
        try:
            self.create_remote_dir(remote_dir_base)

            for version in versions:
                version_dir = os.path.join(local_dir, f"Vr{version}")

                if not os.path.isdir(version_dir):
                    print(f"Version directory {version_dir} does not exist.")
                    continue

                files_to_upload = [
                    f"gko_oracle_vr{version}.zip",
                    f"gko_sql_vr{version}.zip"
                ]

                for file_name in files_to_upload:
                    local_file_path = os.path.join(version_dir, file_name)
                    if os.path.isfile(local_file_path):
                        remote_file_path = os.path.join(remote_dir_base, file_name)
                        print(f"Uploading {local_file_path} to {remote_file_path}")
                        self.sftp.put(local_file_path, remote_file_path)
                        print(f"File {file_name} uploaded successfully.")
                    else:
                        print(f"File {file_name} does not exist in {version_dir}.")
        except Exception as e:
            print(f"Error was found: {e}")


if __name__ == "__main__":
    hostname = os.getenv("SFTP_HOST")
    port = int(os.getenv("SFTP_PORT", 22))
    username = os.getenv("SFTP_USERNAME")
    password = os.getenv("SFTP_PASSWORD")
    directory_production = os.getenv("DIRECTORY_PRODUCTION")

    if not all([hostname, username, password, directory_production]):
        print("Error: Environment variables are not set correctly.")
    else:
        sftp_client = SFTPGko(hostname, port, username, password)

        sftp_client.connect()

        remote_base_dir = "/protegido/"

        versions_to_upload = [682, 683, 684, 685]


        sftp_client.upload_version_files(directory_production, remote_base_dir, versions_to_upload)

        sftp_client.disconnect()
