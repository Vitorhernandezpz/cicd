import os
import re
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell
import builder.setup.validate_settings as vs
from dotenv import load_dotenv
from builder.setup.delphi import delete_dcus
from miscelaneous.send_mail import send_email


logger = get_logger(__file__)

load_dotenv()

PACKAGES_PROJECT = 'likeon'
LIB_PROJECT = 'lib'
WFRETE4_PROJECT = 'wfrete4'
BASE_LIBS_DELPHI = '/wfrete4/Bibliotecas GKO FRETE.groupproj'
SCF_PROJECT = 'scf'
API_CALCULO = 'projetos_innosetup'



directory_homologation = os.getenv('DIRECTORY_HOMOLOGATION')
directory = os.getenv('GKOFRETEDIR')

def filter_relevant_output(output_lines):
    return [line for line in output_lines if "Warning" in line or "Error" in line]


def notification_warning_errors(output_lines, project_name, log_messages, from_email, to_emails):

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

    if warnings_count > 0 or errors_count > 0:
        message = f"Compilation finished with {warnings_count} Warning(s) and {errors_count} Error(s)."


    if warnings_count > 0:
        logger.warning(message)
        subject = f'Compilação de {project_name} - Aviso de Warning'
        send_email(from_email, to_emails, 'warning', message, subject, log_messages)

    # IMPORTANTE: Quebrar compilação somente se tiver erro
    if errors_count > 0:
        logger.error(message)
        subject = f'Compilação de {project_name} - Aviso de Erro'
        send_email(from_email, to_emails, 'error', message, subject, log_messages)
        raise AssertionError(message)


def replace_tag_value(content, tag_ini, tag_end, new_value):
    old_value_substring = extract_xml_tag_content(content, tag_ini, tag_end)

    old_value_exp = fr"{tag_ini}(.*?){tag_end}"
    old_value = re.search(old_value_exp, old_value_substring)

    new_value_subtring = old_value_substring.replace(old_value.group(1).strip(), new_value)
    content = str(content).replace(old_value_substring, new_value_subtring)
    return content


def extract_xml_tag_content(content, tag_ini, tag_end):
    total = len(content)
    start = content.find(tag_ini)
    end = content.find(tag_end)
    return str(content[start:-(total-end-len(tag_end))])


def handle_version_info_tag(content, major, minor, release, build):
    old_value_substring = extract_xml_tag_content(content, '<VerInfo_Keys>', '</VerInfo_Keys>')

    new_value_substring = '<VerInfo_Keys>CompanyName=Senior Sistemas;FileDescription=;'\
        f'FileVersion={major}.{minor}.{release}.{build};InternalName=;'\
            'LegalCopyright=;LegalTrademarks=;OriginalFilename=;'\
                'ProductName=Senior GKO Frete;'\
                    f'ProductVersion={major}.{minor}.{release}.{build};'\
                        'Comments=</VerInfo_Keys>'

    content = str(content).replace(old_value_substring, new_value_substring)
    return content


def set_file_version(filepath, version):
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


def set_output_bin(project_file, version):
    outputbin = f"{os.getenv('OUTPUTBIN')}/Vr{version}"
    logger.info(f'Defining output bin ({outputbin}) for project file: {project_file}')

    with open(project_file, 'r', encoding="utf-8") as file:
        file_content = str(file.read())

    file_content = re.sub(r'<DCC_ExeOutput>.*?</DCC_ExeOutput>', f'<DCC_ExeOutput>{outputbin}</DCC_ExeOutput>', file_content)

    with open(project_file, 'w', encoding="utf-8") as file:
        file.write(file_content)


def compile_packages(project):
    project_file = f'{directory}\\FreteWin\\WFRETE4\\Bibliotecas GKO FRETE.groupproj'
    logger.info(f'Compiling packages project "{project}". Project file: {project_file}')

    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']
    
    output_lines = []

    try:
        for output_line in execute_shell(commandline):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines


def compile_lib_projects(project, version):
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
        for output_line in execute_shell(commandline):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines


def compile_wfrete4_projects(project, version):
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
        for output_line in execute_shell(commandline):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines


def compile_xt_projects(project, version):
    valid_versions = ['682', '683', '685']
    if version not in valid_versions:
        raise ValueError(f"Invalid version {version}. Valid versions are: {', '.join(valid_versions)}")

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
        for output_line in execute_shell(commandline):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Failed to compile project file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
    return output_lines


def compile_scf_projects(project, version):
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
        for output_line in execute_shell(commandline):
            logger.info(output_line)
            output_lines.append(output_line.strip())
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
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


def update_iss_file(iss_path, version, release, build):
    '''Alterar as variaveis dentro do arquivo ISS'''

    logger.info(f'Defining version {version} (Release: {release}, Build: {build}) for project file: {iss_path}')
    try:
        major, minor = parse_version(version)

        with open(iss_path, 'r') as file:
            content = file.read()

        logger.info(f'Defining version {major}.{minor} (Release: {release}, Build: {build}) for ISS file: {iss_path}')


        content = re.sub(r'#define versaoMAIOR ".*?";', f'#define versaoMAIOR "{major}";', content)
        content = re.sub(r'#define versaoMENOR ".*?";', f'#define versaoMENOR "{minor}";', content)
        content = re.sub(r'#define Release ".*?";', f'#define Release "{release}";', content)
        content = re.sub(r'#define Build ".*?";', f'#define Build "{build}";', content)

        output_dir_pattern = r'OutputDir=".*?"'
        new_output_dir = rf'OutputDir="C:\\teste_cicd_bin\\Vr{major}{minor}"'
        content = re.sub(output_dir_pattern, new_output_dir, content)

        with open(iss_path, 'w') as file:
            file.write(content)

        logger.info(f'ISS file updated successfully: {iss_path}')

    except Exception as e:
        logger.error(f'Failed to update ISS file: {e}')
        raise



def compile_api_calculo_32bits(project, version):
    ''' Atualizar e compilar o arquivo ISS com as versões e releases'''

    project_file = f'{directory}/PROJETOS_INNOSETUP/WSSimulacaoCalculo/DLL-WS GKO 32 bits.iss'


    release = os.getenv('RELEASE_VERSION')
    build = os.getenv('BUILD_VERSION')

    logger.info(f'Updating ISS file and compiling project "{project}".')


    update_iss_file(project_file, version, release, build)
    inno_setup_path = os.getenv("InnoSetup", r"C:\\Program Files (x86)\\Inno Setup 5")


    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    os.chdir(inno_setup_path)
    commandline = [f'ISCC.exe', project_file]
    try:
        for output_line in execute_shell(commandline):
            logger.info(output_line)
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)


def compile_api_calculo_64bits(project, version):
    ''' Atualizar e compilar o arquivo ISS com as versões e releases'''

    project_file = f'{directory}/PROJETOS_INNOSETUP/WSSimulacaoCalculo/DLL-WS GKO 64 bits.iss'


    release = os.getenv('RELEASE_VERSION')
    build = os.getenv('BUILD_VERSION')

    logger.info(f'Updating ISS file and compiling project "{project}".')


    update_iss_file(project_file, version, release, build)
    inno_setup_path = os.getenv("InnoSetup", r"C:\\Program Files (x86)\\Inno Setup 5")


    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    os.chdir(inno_setup_path)
    commandline = [f'ISCC.exe', project_file]
    try:
        for output_line in execute_shell(commandline):
            logger.info(output_line)
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)



def display_output(display):
    logger.info('\n\n')
    logger.info('################################## *********************************** ###################################')
    logger.info(f'################################## {display.center(35)} ###################################')
    logger.info('################################## *********************************** ###################################')



def compile_projects():
    ''' Compila BibliotecaGKOFRETE'''
    log_messages = []
    display_output(f'Starting compile packages {PACKAGES_PROJECT}')
    output_lines = compile_packages(PACKAGES_PROJECT)
    if output_lines is None:
         output_lines = []

    log_messages.extend(output_lines)
    logger.info(f"Output lines after compilation for {PACKAGES_PROJECT}: {output_lines}")

    relevant_output = filter_relevant_output(output_lines)
    notification_warning_errors(relevant_output, PACKAGES_PROJECT, "\n".join(log_messages), from_email='compilador@senior.com.br', to_emails='debora.silva@senior.com.br')
    display_output(f'Ending compile packages {PACKAGES_PROJECT}')


    versions = []
    match os.getenv('ENVIRONMENT'):
        case vs.ENV_HOMOLOG:
            versions = str(os.getenv('VERSIONS_HOMOLOGATION')).split(',')
        case vs.ENV_PRODUCTION:
            versions = str(os.getenv('VERSIONS_PRODUCTION')).split(',')
        case _:
            pass

    for version in versions:

        compile_and_check_project(LIB_PROJECT, version, compile_lib_projects)
        compile_and_check_project(WFRETE4_PROJECT, version, compile_wfrete4_projects)
        compile_and_check_project(SCF_PROJECT, version, compile_scf_projects)

        #projeto é XT
        compile_and_check_project(WFRETE4_PROJECT, version, compile_xt_projects)

        compile_and_check_project(API_CALCULO, version, compile_api_calculo_32bits)
        compile_and_check_project(API_CALCULO, version, compile_api_calculo_64bits)

    send_email(from_email='compilador@senior.com.br', to_emails='debora.silva@senior.com.br', context ='success_compilation', subject='Compilação Realizada', content ="Compilação foi realizada com sucesso.")

    send_email(from_email='compilador@senior.com.br', to_emails='debora.silva@senior.com.br', context ='success_compilation', subject='Compilação Realizada', content ="Compilação foi realizada com sucesso.")

def compile_and_check_project(project_name, version=None, compile_function=None):


    log_messages = []
    display_output(f'Starting compile project {project_name} v{version}')

    if version:
        output_lines = compile_function(project_name, version)
    else:
         output_lines = compile_function()

    if output_lines is None:
        output_lines = []

    log_messages.extend(output_lines)
    logger.info(f"Output lines after compilation for {project_name}: {output_lines}")

    relevant_output = filter_relevant_output(output_lines)
    notification_warning_errors(relevant_output, project_name, "\n".join(log_messages), from_email='compilador@senior.com.br', to_emails='debora.silva@senior.com.br')

    display_output(f'Ending compile project {project_name} v{version}')

def compile_delphi():

    set_delphi_compile_env_vars()

    #delete_dcus()

    compile_projects()