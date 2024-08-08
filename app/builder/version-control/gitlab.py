import os
import subprocess
import logging


logger = logging.getLogger(__name__)
directory = os.getenv('GKOFRETEDIR')



def execute_git_command(git_operation:str, args: list = []):
    command_line = ['git']
    command_line.append(git_operation)
    command_line.extend(args)
    return subprocess.run(command_line)


def clone():
     repo_urls = [f'https://git.senior.com.br/gko/{project.strip()}.git' 
    for project in str(os.getenv('PROJECTS')).split(',')
    ]
    for repo_url in repo_urls:
        repo_name = repo_url.split('/')[-1].replace('.git', '')
        clone_dir = f"{directory}/{repo_name}"


#  Metodo clone repo clonedir
        result = execute_git_command(
            ["git", "clone", repo_url, clone_dir],
            capture_output=True, text=True)

        if result.returncode == 0:
            logger.info(
                f"Clone of the repository {repo_name} carried out sucessufully"
                )
        else:
            logger.error(
                f"Error when cloning repository {repo_name}: {result.stderr}"
                )


clone()


def pull():
    if not directory:
        logger.error(f"Error: the path '{directory}' its not define")

    directories = (os.getenv('PROJECTS')).split(',')

    for d in directories:
        full_directory = os.path.join(directory, d)
        try:
            os.chdir(full_directory)
            logger.info(f"Working directory changed to: '{os.getcwd()}'")

            subprocess.run(['git', 'pull'], check=True)
            logger.info(f'Successful checkout in {d}')

        except subprocess.CalledProcessError as e:
            logger.error(f"Error when checkout {d}: {e}")
        except FileNotFoundError:
            logger.error(f"Diretory {full_directory} not found.")
        except Exception as e:
            logger.error(f"Unexpected error when accessing {d}: {e}")


pull()


def checkout(branches: list):
    for branch in branches:
        execute_git_command('checkout', [branch])
branch_name = os.getenv('ENVIRONMENT', 'homolog,develop,master').split(',')


checkout(branch_name)


def git_create_tag(tag_name: str, message: str = ''):
    if message:
        args = (['-a', tag_name, '-m', message])
    else:
        args = ['tag', tag_name]
    execute_git_command('tag', args)


def push_tag(tag_name: str, message: str = ''):
    git_create_tag(tag_name, message)
    execute_git_command('push', ['origin', tag_name])

try:
    push_tag('v1-2', 'Teste novo')
    logger.info("Tag created and pushed successfully!")

except subprocess.CalledProcessError as e:
    logger.error(f"Error creating or pushing the tag: {e}")


def merge_branch(branch_name: str):
    execute_git_command('merge', [branch_name])
try:
    merge_branch('')
    logger.info("Merge completed successfully!")
except subprocess.CalledProcessError as e:
    logger.error(f"Error merge: {e}")



