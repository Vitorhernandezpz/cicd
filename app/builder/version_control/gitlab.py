import os
import subprocess
import logging
from dotenv import load_dotenv


load_dotenv()


logger = logging.getLogger(__name__)
directory = os.getenv('GKOFRETEDIR')



def execute_git_command(git_operation:str, args: list = []):
    command_line = ['git']
    command_line.append(git_operation)
    command_line.extend(args)
    subprocess.run(command_line)

def execute(cmd):
    popen = subprocess.Popen(cmd, stdout=subprocess.PIPE, universal_newlines=True)
    for stdout_line in iter(popen.stdout.readline, ""):
        yield stdout_line 
    popen.stdout.close()
    return_code = popen.wait()
    if return_code:
        raise subprocess.CalledProcessError(return_code, cmd)




def clone():
    repo_tokens = str(os.getenv('PROJECTS_TOKENS')).split(',')
    for i, project in enumerate(str(os.getenv('PROJECTS')).split(',')):
        repo_url = f'https://oauth2:{repo_tokens[i]}@git.senior.com.br/gko/{project.strip()}.git' 
        repo_name = repo_url.split('/')[-1].replace('.git', '')
        clone_dir = f"{directory}/{repo_name}"
        
        if not os.path.exists(f'{clone_dir}/.git'):
            logger.warning(f'Cloning project "{repo_name}"...')
            
            for output_line in execute (["git", "clone", repo_url, clone_dir]):
                logger.warning(output_line, end="")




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




def checkout():
    for project in str(os.getenv('PROJECTS')).split(','):
        branch = os.getenv('ENVIRONMENT')
        
        logger.warning(f'Doing checkout project "{project}" on branch "{branch}"...')
        os.chdir(f'{directory}/{project}')
        
        for output_line in execute ( ["git", "checkout", branch]):
            logger.warning(output_line, end="")



def git_create_tag(tag_name: str, message: str = ''):
    if message:
        args = (['-a', tag_name, '-m', message])
    else:
        args = ['tag', tag_name]
    execute_git_command('tag', args)


def push_tag(tag_name: str, message: str = ''):
    git_create_tag(tag_name, message)
    execute_git_command('push', ['origin', tag_name])
'''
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

'''

