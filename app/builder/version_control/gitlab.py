import os
import csv
import stat
import shutil
import subprocess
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


def _sum_lines_for_group(projects_env_key: str, tokens_env_key: str, group_name: str):
    """Generic helper: clones projects from a group, checks out master and sums lines via cloc"""
    cloc_path = os.getenv('CLOC_PATH', 'cloc')
    projects_env = os.getenv(projects_env_key)
    tokens_env = os.getenv(tokens_env_key)

    if not projects_env or not tokens_env:
        logger.error(f"Environment variables {projects_env_key} or {tokens_env_key} are missing")
        return

    projects = projects_env.split(',')
    repo_tokens = tokens_env.split(',')

    total_lines_all_projects = 0
    project_results = []

    for i, project in enumerate(projects):
        project = project.strip()
        repo_url = f'https://oauth2:{repo_tokens[i].strip()}@git.senior.com.br/gko-plus/{project}.git'

        clone_dir = get_project_path(project)

        if not os.path.exists(f'{clone_dir}/.git'):
            logger.info(f'Cloning project "{project}"...')
            execute_git_command("clone", [repo_url, clone_dir])

        os.chdir(clone_dir)

        logger.info(f'Checking out master for project "{project}"...')
        execute_git_command("checkout", ["master"])
        execute_git_command("pull", ["origin", "master"])

        cloc_path_resolved = cloc_path.strip('"\'').replace('\\', '/')
        git_bash = os.getenv('GIT_BASH_PATH', 'C:/Program Files/Git/bin/bash.exe')
        command_line = [git_bash, '-c', f'"{cloc_path_resolved}" . --csv']
        logger.info(f'Running cloc on {project}...')
        try:
            result = subprocess.run(command_line, capture_output=True, text=True)
            cloc_output = result.stdout.splitlines()
            logger.info(f'cloc raw output for {project}:\n{result.stdout}')

            sum_code_lines = 0
            for line in cloc_output:
                if ',SUM,' in line:
                    parts = line.strip().split(',')
                    sum_code_lines = sum(int(p) for p in parts if p.lstrip('-').isdigit())
                    break

            logger.info(f'Total lines for {project}: {sum_code_lines}')
            total_lines_all_projects += sum_code_lines
            project_results.append({'project': project, 'total_lines': sum_code_lines})
        except Exception as e:
            logger.error(f'Failed to execute cloc on {project}: {e}')
        finally:
            os.chdir(directory)
            try:
                def _remove_readonly(func, path, _):
                    os.chmod(path, stat.S_IWRITE)
                    func(path)
                shutil.rmtree(clone_dir, onerror=_remove_readonly)
                logger.info(f'Deleted cloned directory: {clone_dir}')
            except Exception as e:
                logger.error(f'Failed to delete directory {clone_dir}: {e}')

    logger.info(f'====================================')
    logger.info(f'TOTAL LINES [{group_name}]: {total_lines_all_projects}')
    logger.info(f'====================================')

    csv_output_dir = os.getenv('CLOC_CSV_OUTPUT_PATH', directory)
    csv_file = os.path.join(csv_output_dir, f'cloc_{group_name}.csv')
    try:
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['project', 'total_lines'])
            writer.writeheader()
            writer.writerows(project_results)
            writer.writerow({'project': 'TOTAL', 'total_lines': total_lines_all_projects})
        logger.info(f'CSV saved at: {csv_file}')
    except Exception as e:
        logger.error(f'Failed to write CSV: {e}')


def sum_lines_products_gkoplus():
    """Clones gkoplus projects and sums total lines via cloc"""
    _sum_lines_for_group('PROJECTS_GKOPLUS', 'PROJECTS_TOKENS_GKOPLUS', 'gkoplus')


def sum_lines_products_gkoplf():
    """Clones gkoplf projects and sums total lines via cloc"""
    _sum_lines_for_group('PROJECTS_GKOPLF', 'PROJECTS_TOKENS_GKOPLF', 'gkoplf')


def sum_lines_products_gkoplus_arquivados():
    """Clones gkoplus_arquivados projects and sums total lines via cloc"""
    _sum_lines_for_group('PROJECTS_GKOPLUS_ARQUIVADOS', 'PROJECTS_TOKENS_GKOPLUS_ARQUIVADOS', 'gkoplus_arquivados')


