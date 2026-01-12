import os
from datetime import datetime
import argparse

def register_hotfix(task_number, reason):
    
    release_number = os.environ.get('BUILD_VERSION')
    build_number = os.environ.get('RELEASE_VERSION')

    log_entry = (f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - "
                 f"Task: {task_number} - "
                 f"Reason: {reason} - "
                 f"Release: {release_number} - "
                 f"Build: {build_number}\n")


    log_file_path = "C:/devops/ci-cd/app/miscelaneous/hotfixes/logs.txt"


    if not os.path.exists(log_file_path):
        with open(log_file_path, 'w', encoding='utf-8') as f:
            f.write("Hotfix Logs\n")
            f.write("===========\n")


    with open(log_file_path, 'a', encoding='utf-8') as f:
        f.write(log_entry)

    print("Hotfix successfully registered!")

def main():
    parser = argparse.ArgumentParser(description="Register a hotfix")

    parser.add_argument('-t', '--task_number', required=True, help="The task number associated with the hotfix")
    parser.add_argument('-r', '--reason', required=True, help="The reason for the hotfix")

    args = parser.parse_args()


    register_hotfix(args.task_number, args.reason)

if __name__ == '__main__':
    main()
