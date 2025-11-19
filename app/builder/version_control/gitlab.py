import os
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell
from builder.runners.delphi import display_output

from dotenv import load_dotenv


load_dotenv()

logger = get_logger(__name__)


directory = os.getenv('GKOFRETEDIR')
release = os.getenv('RELEASE_VERSION')
build = os.getenv('BUILD_VERSION')


def process_projects(callback):
    projects = str(os.getenv('PROJECTS')).split(',')
    branch = os.getenv('ENVIRONMENT')
    for project in projects:
        os.chdir(get_project_path(project))
        if project == 'util':
            branch = 'develop'
        callback(project, branch)


def execute_git_command(git_operation: str, args: list = []):
    command_line = ['git']
    command_line.append(git_operation)
    command_line.extend(args)
    try:
        for output_line in execute_shell(command_line):
            logger.info(output_line)
    except Exception as e:
        message = (
            f'Fail on execute git operation {git_operation}. Message: {e}')
        logger.error(message)
        raise AssertionError(message)


def get_project_path(project):
    if project == 'wfrete4':
        return f"{directory}/FreteWin/{project}"
    return f"{directory}/{project}"


def clone():
    repo_tokens = str(os.getenv('PROJECTS_TOKENS')).split(',')
    for i, project in enumerate(str(os.getenv('PROJECTS')).split(',')):
        repo_url = (
            f'https://oauth2:{repo_tokens[i]}@git.senior.com.br/gko/{project.strip()}.git')
        repo_name = repo_url.split('/')[-1].replace('.git', '')

        clone_dir = get_project_path(repo_name)

        if not os.path.exists(f'{clone_dir}/.git'):
            logger.info(f'Cloning project "{repo_name}"...')
            execute_git_command("clone", [repo_url, clone_dir])


def pull():
    ''' Caso o git pull perca a referencia do token e o mesmo ainda esteja valido
        subsstituit o scritp para que ele leia como pull origin branc'''
    def pull_callback(project, branch):
        display_output(
            f'Pulling project "{project}" from branch "{branch}"...')
        #execute_git_command("pull", ["origin", branch])
        execute_git_command("pull")
    
    process_projects(pull_callback)


def checkout():
    def checkout_callback(project, branch):
        display_output(
            f'Doing checkout project "{project}" from branch "{branch}"...')
        execute_git_command("checkout", [branch])
    process_projects(checkout_callback)


def git_create_tag(tag_name: str, message: str = ''):
    if message:
        args = (['-a', tag_name, '-m', message])
    else:
        args = ['tag', tag_name]
    execute_git_command('tag', args)


def push_tag(tag_name: str, message: str = ''):
    git_create_tag(tag_name, message)
    execute_git_command("push", ["origin", tag_name])


def commit():
    execute_git_command("commit", ["-m", f'Update Release {release}.{build}'])


def restore():
    def restore_callback(project, branch):
        display_output(
            f'Doing restore project "{project}" from branch "{branch}"...')
        execute_git_command("restore", ["."])
    process_projects(restore_callback)


def log():
    def log_callback(project, branch):
        display_output(
            f'Searching the last log on "{project}" from branch "{branch}"...')
        execute_git_command("rev-parse", ["HEAD"])
    process_projects(log_callback)


## ADIÇÃO PARA FUNCIONAMENTO DE XT

def add():
    def log_callback(project, branch):
        display_output(
            f'Add  everthing on "{project}" from branch "{branch}"...')
        execute_git_command("add", ["."])
    process_projects(log_callback)


def update_master_from_develop():
    """Atualiza a branch master com as alterações da branch develop"""
    def update_master_callback(project, branch):
        display_output(f'Updating master branch from develop for project "{project}"...')
        execute_git_command("checkout", ["develop"])
        execute_git_command("pull", ["origin", "develop"])
        execute_git_command("checkout", ["master"])
        execute_git_command("pull", ["origin", "master"])
        execute_git_command("merge", ["develop"])
        execute_git_command("push", ["origin", "master"])
        logger.info(f'Master branch updated from develop for project "{project}"')
    
    process_projects(update_master_callback)


def create_release_tag():
    """Cria uma tag baseada no release.build e faz push para o repositório"""
    tag_name = f"v{release}.{build}"
    message = f"Release {release}.{build}"
    
    def create_tag_callback(project, branch):
        display_output(f'Creating tag "{tag_name}" for project "{project}"...')
        execute_git_command("checkout", ["develop"])
        git_create_tag(tag_name, message)
        execute_git_command("push", ["origin", tag_name])
        logger.info(f'Tag "{tag_name}" created and pushed for project "{project}"')
    
    process_projects(create_tag_callback)

