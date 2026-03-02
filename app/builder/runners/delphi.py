import os
import re
import time
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell
import builder.setup.validate_settings as vs
from dotenv import load_dotenv
from builder.setup.delphi import delete_dcus
from miscelaneous.send_mail import send_email
from datetime import datetime
from builder.runners.const import QA_EXE_VERSION
from monitoring.resource_monitor import ResourceMonitor

logger = get_logger(__file__)

load_dotenv()

PACKAGES_PROJECT = 'likeon'
LIB_PROJECT = 'lib'
WFRETE4_PROJECT = 'wfrete4'
BASE_LIBS_DELPHI = '/wfrete4/Bibliotecas GKO FRETE.groupproj'
SCF_PROJECT = 'scf'
API_CALCULO = 'projetos_innosetup'
PCONV_PROJECT = 'Conversor'
PMIGRACAO_PROJECT = 'MigracaoDados'
UTIL_PROJECT = 'util'

directory_homologation = os.getenv('DIRECTORY_HOMOLOGATION')
directory = os.getenv('GKOFRETEDIR')

def filter_relevant_output(output_lines):
    return [line for line in output_lines if "Warning" in line or "Error" in line]


def maybe_delay_or_hold(tag):
    hold = str(os.getenv('DEBUG_HOLD_FOREVER', 'true')).lower() in ('1', 'true', 'yes', 'on')
    delay_raw = os.getenv('DEBUG_DELAY_SECONDS', '0')
    try:
        delay = int(delay_raw) if delay_raw else 0
    except ValueError:
        delay = 0

    tags_raw = os.getenv('DEBUG_LOOP_TAGS', '')
    tags = [t.strip() for t in tags_raw.split(',') if t.strip()] if tags_raw else []

    apply_for_all = not tags
    should_apply = apply_for_all or ('*' in tags) or (tag in tags)

    if not should_apply:
        return

    # Contabiliza chamadas por tag para aplicar atrasos diferentes
    global _delay_invocations
    try:
        _delay_invocations
    except NameError:
        _delay_invocations = {}

    count = _delay_invocations.get(tag, 0)

    if hold:
        if count == 0:
            logger.info(f'Atraso habilitado (1ª chamada) para {tag}: 360s.')
            time.sleep(360)
        elif count == 1:
            logger.info(f'Atraso habilitado (2ª chamada) para {tag}: 60s.')
            time.sleep(60)
        elif delay > 0:
            logger.info(f'Atraso habilitado (chamada {count+1}) para {tag}: {delay}s.')
            time.sleep(delay)
    elif delay > 0:
        logger.info(f'Atraso habilitado para {tag}: {delay}s.')
        time.sleep(delay)

    _delay_invocations[tag] = count + 1
    
_notified_today = {}
def fail_on_warnings_errors(output_lines, project_name):
    warnings_count = 0
    errors_count = 0

    for line in output_lines:
        if "Warning" in line:
            parts = line.split()
            if parts[0].isdigit():
                warnings_count += int(parts[0])
        elif "Error" in line:
            parts = line.split()
            if parts[0].isdigit():
                errors_count += int(parts[0])

    if warnings_count == 0 and errors_count == 0:
        return 

    today = datetime.now().date()
    signature = f"{project_name}:{warnings_count}:{errors_count}:{hash(''.join(output_lines))}"


    if _notified_today.get(signature) == today:
        logger.info(f"[{project_name}] Erro já notificado hoje. Ignorando reenvio.")
        return

    _notified_today[signature] = today

    message = f"Compilation finished with {warnings_count} Warning(s) and {errors_count} Error(s)."

    if warnings_count > 0 or errors_count > 0:
        message = f"Compilation finished with {warnings_count} Warning(s) and {errors_count} Error(s)."


    if warnings_count > 0:
        logger.warning(message)
        raise AssertionError(message)

    if errors_count > 0:
        logger.error(message)
        raise AssertionError(message)


def replace_tag_value(content, tag_ini, tag_end, new_value):
    old_value_substring = extract_xml_tag_content(content, tag_ini, tag_end)
    
    if not old_value_substring or tag_ini not in old_value_substring or tag_end not in old_value_substring:
       raise ValueError(f"Tag not found in content: {tag_ini} ... {tag_end}")
    
    old_value_exp = fr"{tag_ini}(.*?){tag_end}"
    old_value = re.search(old_value_exp, old_value_substring)
    
    if not old_value:
        raise ValueError(f"No value found between tags: {tag_ini} ... {tag_end}")

    new_value_subtring = old_value_substring.replace(old_value.group(1).strip(), new_value)
    content = str(content).replace(old_value_substring, new_value_subtring)
    return content


def extract_xml_tag_content(content, tag_ini, tag_end):
    total = len(content)
    start = content.find(tag_ini)
    end = content.find(tag_end)
    return str(content[start:-(total-end-len(tag_end))])


def handle_version_info_tag(content, major, minor, release, build):
    version_string = f"{major}.{minor}.{release}.{build}"

    new_value_substring = '<VerInfo_Keys>CompanyName=Senior Sistemas;FileDescription=;'\
        f'FileVersion={major}.{minor}.{release}.{build};InternalName=;'\
            'LegalCopyright=;LegalTrademarks=;OriginalFilename=;'\
                'ProductName=Senior GKO Frete;'\
                    f'ProductVersion={major}.{minor}.{release}.{build};'\
                        'Comments=</VerInfo_Keys>'

    content = re.sub(r'FileVersion=\d+\.\d+\.\d+\.\d+', f'FileVersion={version_string}', content)
    content = re.sub(r'ProductVersion=\d+\.\d+\.\d+\.\d+', f'ProductVersion={version_string}', content)
    return content


def set_file_version(filepath, version):
    if 'PConv'in filepath or 'PMigracao' in filepath:
        major = '1'
        minor = '0'
        release = os.getenv('RELEASE_PCONV')
        build = '1'
    else:
        file_content = ''
        major = version[0]
        minor = version[1:]
        release = os.getenv('RELEASE_VERSION')
        build = os.getenv('BUILD_VERSION')

    logger.info(f'Defining version {major}.{minor}.{release}.{build} for project file: {filepath}')


    with open(filepath, 'r', encoding="utf-8") as file:
        file_content = file.read()

    file_content = replace_tag_value(file_content, '<VerInfo_MajorVer>', '</VerInfo_MajorVer>', major)
    file_content = replace_tag_value(file_content, '<VerInfo_MinorVer>', '</VerInfo_MinorVer>', minor)
    file_content = replace_tag_value(file_content, '<VerInfo_Release>', '</VerInfo_Release>', release)
    file_content = replace_tag_value(file_content, '<VerInfo_Build>', '</VerInfo_Build>', build)
    file_content = handle_version_info_tag(file_content, major, minor, release, build)


    with open(filepath, 'w', encoding="utf-8") as file:
        file.write(file_content)



def set_delphi_compile_env_vars():
    os.environ['BDS'] = 'C:\\Program Files (x86)\\Embarcadero\\RAD Studio\\9.0'
    os.environ['BDSCOMMONDIR'] = 'C:\\Users\\Public\\Documents\\RAD Studio\\9.0'
    os.environ["FrameworkDir"] = 'C:\\Windows\\Microsoft.NET\\Framework\\v3.5'
    os.environ["InnoSetup"] = 'C:\\Program Files (x86)\\Inno Setup 5'
    os.environ['FrameworkVersion'] = 'v3.5'
    os.environ['FrameworkSDKDir'] = ''
    os.environ['PATH'] = '%FrameworkDir%;%FrameworkSDKDir%;C:\\Program Files (x86)\\Embarcadero\\RAD Studio\\9.0\\bin;C:\\Program Files (x86)\\Embarcadero\\RAD Studio\\9.0\\bin64;%PATH%'
    os.environ['LANGDIR'] = 'EN'

def set_output_bin(project_file, version,system='gfwin'):
    if system == 'pconv':
        outputbin = f"{os.getenv('OUTPUTBIN')}/Vr{version}/pconv"
    elif system == 'gfwin':
        outputbin = f"{os.getenv('OUTPUTBIN')}/Vr{version}"
    else:
        raise ValueError(f"Invalid system '{system}'. Expected 'gfwin' or 'pconv'.")
    logger.info(f'Defining output bin ({outputbin}) for project file: {project_file}')

    with open(project_file, 'r', encoding="utf-8") as file:
        file_content = str(file.read())

    file_content = re.sub(r'<DCC_ExeOutput>.*?</DCC_ExeOutput>', f'<DCC_ExeOutput>{outputbin}</DCC_ExeOutput>', file_content)

    with open(project_file, 'w', encoding="utf-8") as file:
        file.write(file_content)


def compile_delphi_packages(project, on_start=None):
    project_file = f'{directory}\\FreteWin\\WFRETE4\\Bibliotecas GKO FRETE.groupproj'
    logger.info(f'Compiling packages project "{project}". Project file: {project_file}')

    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']

    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines


def compile_lib_projects(project, version, on_start=None):
    project_file = f'{directory}/lib/lib-win-ws/WSGKO.dproj'

    set_file_version(project_file, version)

    set_output_bin(project_file, version)

    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']

    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines

def compile_pmigracao_projects(project, version, on_start=None):
    project_file = f'{directory}/FreteWin/wfrete4/MigracaoDados/PMigracaoDBEX.dproj'

    set_file_version(project_file, version)

    set_output_bin(project_file, version)

    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']

    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines

def compile_pconv_projects(project, version, on_start=None):
    project_file = f'{directory}/FreteWin/wfrete4/{project}/PConv{version}_DXE_DBEX.dproj'

    set_file_version(project_file, version)

    set_output_bin(project_file, version,'pconv')

    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']

    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines

def compile_wfrete4_projects(project, version, on_start=None):
    project_file = f'{directory}/FreteWin/wfrete4/Fontes/PrSCF{version}_DXE_DBEX.dproj'

    set_file_version(project_file, version)

    set_output_bin(project_file, version)

    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']

    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines


def compile_xt_projects(project, version, on_start=None):
    valid_versions = ['682', '683', '685', '686','701']
    if version not in valid_versions:
        logger.info(f"Invalid version {version}. Valid versions are: {', '.join(valid_versions)}")
        return


    project_file = f'{directory}/FreteWin/wfrete4/Fontes/PrSCF{version}_DXE_DBEX_XT.dproj'

    set_file_version(project_file, version)
    set_output_bin(project_file, version)

    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']

    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Failed to compile project file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines


def compile_scf_projects(project, version, on_start=None):
    project_file = f'{directory}/Scf/scf-win-srv/SCF_WIN_SRV_Vr{version}.dproj'

    set_file_version(project_file, version)

    set_output_bin(project_file, version)

    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']


    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines

def compile_api_calculo(project, version, on_start=None):
    project_file = f'{directory}/FreteWin/wfrete4/FontesDLL/CalFrete/Vr102/PrWebServiceCalcFrete.dproj'

    set_file_version(project_file, version)

    set_output_bin(project_file, version)

    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']


    output_lines = []

    try:
        for output_line in execute_shell(commandline, on_start=on_start):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile project file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines

def parse_version(version):
    if '.' in version:

        return version.split('.')
    elif len(version) > 1:
        major = version[0]
        minor = version[1:]
        return major, minor

    else:
        raise ValueError(f"Invalid version format: {version}")


def display_output(display):
    logger.info('\n\n')
    logger.info('################################## *********************************** ###################################')
    logger.info(f'################################## {display.center(35)} ###################################')
    logger.info('################################## *********************************** ###################################')



def compile_all_projects():

    set_delphi_compile_env_vars()

    versions = []
    match os.getenv('ENVIRONMENT'):
        case vs.ENV_HOMOLOG:
            versions = str(os.getenv('VERSIONS_HOMOLOGATION')).split(',')
        case vs.ENV_PRODUCTION:
            versions = str(os.getenv('VERSIONS_PRODUCTION')).split(',')
        case vs.ENV_OFICIAL_HOTFIX:
            versions = str(os.getenv('VERSION_HOTFIX')).split(',')
        case _:
            pass

    for version in versions:

        compile_and_check_project(LIB_PROJECT, version, compile_lib_projects)
        compile_and_check_project(WFRETE4_PROJECT, version, compile_wfrete4_projects)
        compile_and_check_project(SCF_PROJECT, version, compile_scf_projects)
        compile_and_check_project(WFRETE4_PROJECT, version, compile_xt_projects)
        compile_and_check_project(WFRETE4_PROJECT, version, compile_api_calculo)


def compile_and_check_project(project_name, version=None, compile_function=None):

    log_messages = []
    display_output(f'Starting compile project {project_name} v{version}')

    monitor = None
    on_start = None
    try:
        tag = f"delphi_{project_name}_v{version}" if version is not None else f"delphi_{project_name}"
        if ResourceMonitor.enabled_from_env(default=True):
            monitor = ResourceMonitor(ResourceMonitor.config_from_env(tag))
            monitor.start()
            on_start = monitor.attach_popen

        # compile_function deve aceitar (project_name, version, on_start=None)
        output_lines = compile_function(project_name, version, on_start=on_start)
    finally:
        if monitor is not None:
            monitor.stop()

    if output_lines is None:
        output_lines = []

    log_messages.extend(output_lines)
    logger.info(f"Output lines after compilation for {project_name}: {output_lines}")

    relevant_output = filter_relevant_output(output_lines)
    fail_on_warnings_errors(relevant_output, project_name)

    display_output(f'Ending compile project {project_name} v{version}')

def compile_all_delphi_projects():

    #delete_dcus()
    compile_packages()

    compile_all_projects()

def compile_pconv_versions_projects_and_pmigracao():

    versions = []
    versions = str(os.getenv('VERSIONS_PCONV')).split(',')
    display_output(f'Starting compile pconv projects')
    
    set_delphi_compile_env_vars()

    for version in versions:

        compile_and_check_project(PCONV_PROJECT, version, compile_pconv_projects)
    
    compile_and_check_project(PMIGRACAO_PROJECT,'20',compile_pmigracao_projects)

        
def compile_packages():
    
    set_delphi_compile_env_vars()
    
    ''' Compila BibliotecaGKOFRETE'''
    log_messages = []
    display_output(f'Starting compile packages {PACKAGES_PROJECT}')

    monitor = None
    on_start = None
    try:
        if ResourceMonitor.enabled_from_env(default=True):
            monitor = ResourceMonitor(ResourceMonitor.config_from_env(f"delphi_packages_{PACKAGES_PROJECT}"))
            monitor.start()
            on_start = monitor.attach_popen

        output_lines = compile_delphi_packages(PACKAGES_PROJECT, on_start=on_start)
    finally:
        if monitor is not None:
            monitor.stop()

    if output_lines is None:
        output_lines = []

    log_messages.extend(output_lines)
    logger.info(f"Output lines after compilation for {PACKAGES_PROJECT}: {output_lines}")

    relevant_output = filter_relevant_output(output_lines)
    fail_on_warnings_errors(relevant_output, PACKAGES_PROJECT)
    display_output(f'Ending compile packages {PACKAGES_PROJECT}')    
    
    
def compile_qa_project():
    set_delphi_compile_env_vars()
    # maybe_delay_or_hold('compile_qa_project')
    compile_and_check_project(WFRETE4_PROJECT, QA_EXE_VERSION, compile_wfrete4_projects)
    compile_and_check_project(WFRETE4_PROJECT, QA_EXE_VERSION, compile_xt_projects)
        