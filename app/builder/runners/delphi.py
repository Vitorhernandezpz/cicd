import os
import re
from miscelaneous.logger import get_logger
from miscelaneous.shell_utils import execute_shell
import builder.setup.validate_settings as vs
from dotenv import load_dotenv
from builder.setup.delphi import delete_dcus

logger = get_logger(__file__)

load_dotenv()

PACKAGES_PROJECT = 'likeon'
LIB_PROJECT = 'lib'
WFRETE4_PROJECT = 'wfrete4'
BASE_LIBS_DELPHI = '/wfrete4/Bibliotecas GKO FRETE.groupproj'
SCF_PROJECT = 'scf'


directory = os.getenv('GKOFRETEDIR')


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
    file_content = handle_version_info_tag(file_content, major, minor, build, release)

    with open(filepath, 'w', encoding="utf-8") as file:
        file.write(file_content)


# Poderiamos definir issono DOTENV?
def set_delphi_compile_env_vars():
    os.environ['BDS'] = 'C:\\Program Files (x86)\\Embarcadero\\RAD Studio\\9.0'
    os.environ['BDSCOMMONDIR'] = 'C:\\Users\\Public\\Documents\\RAD Studio\\9.0'
    os.environ["FrameworkDir"] = 'C:\\Windows\\Microsoft.NET\\Framework\\v3.5'
    os.environ['FrameworkVersion'] = 'v3.5'
    os.environ['FrameworkSDKDir'] = ''
    os.environ['PATH'] = '%FrameworkDir%;%FrameworkSDKDir%;C:\\Program Files (x86)\\Embarcadero\\RAD Studio\\9.0\\bin;C:\\Program Files (x86)\\Embarcadero\\RAD Studio\\9.0\\bin64;%PATH%'
    os.environ['LANGDIR'] = 'EN'


def set_output_bin(project_file, version):
    outputbin = f"{os.getenv('OUTPUTBIN')}/Vr{version}"
    logger.info(f'Defining output bin ({outputbin}) for project file: {project_file}')
    
    with open(project_file, 'r', encoding="utf-8") as file:
        file_content = str(file.read())
        
    key1 = '<DCC_ExeOutput>..\\Bin</DCC_ExeOutput>'
    key2 = '<DCC_ExeOutput>Bin</DCC_ExeOutput>'
    outputbin = f'<DCC_ExeOutput>{outputbin}</DCC_ExeOutput>'
    file_content = file_content.replace(key1, outputbin).replace(key2, outputbin)

    with open(project_file, 'w', encoding="utf-8") as file:
        file.write(file_content)


def compile_packages(project):
    project_file = f'{directory}\\FreteWin\\WFRETE4\\Bibliotecas GKO FRETE.groupproj'
    logger.info(f'Compiling packages project "{project}". Project file: {project_file}')
    
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']
    try:
        for output_line in execute_shell(commandline):
            logger.info(output_line)
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message) 
        raise AssertionError(message)       



def compile_lib_projects(project, version):
    project_file = f'{directory}/lib/lib-win-ws/WSGKO.dproj'
    
    set_file_version(project_file, version)
    
    set_output_bin(project_file, version)
    
    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']
    try:
        for output_line in execute_shell(commandline):
            logger.info(output_line)
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)
        raise AssertionError(message)
        
        
def compile_wfrete4_projects(project, version):
    project_file = f'{directory}/FreteWin/wfrete4/Fontes/PrSCF{version}_DXE_DBEX.dproj'
    
    set_file_version(project_file, version)
    
    set_output_bin(project_file, version)
    
    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']
    try:
        for output_line in execute_shell(commandline):
            logger.info(output_line)
    except Exception as e:
        message = f'Fail to compile packages file {project_file}. Message: {e}'
        logger.error(message)        
        raise AssertionError(message)


def compile_scf_projects(project, version):
    project_file = f'{directory}\Scf\scf-win-srv\SCF_WIN_SRV_{version}.droj'
    
    set_file_version(project_file, version)
    
    set_output_bin(project_file, version)
    
    logger.info(f'Compiling project "{project}". Project file: {project_file}')
    commandline = [f'{os.getenv("FrameworkDir")}\\MSBuild.exe',
                   project_file,
                   '/p:Configuration=Release',
                   '/t:Build']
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
    
    display_output(f'starting compile packages {PACKAGES_PROJECT}')
    compile_packages(PACKAGES_PROJECT)
    display_output(f'ending compile packages {PACKAGES_PROJECT}')
    
    versions = []
    match os.getenv('ENVIRONMENT'):
        case vs.ENV_HOMOLOG:
            versions = str(os.getenv('VERSIONS_HOMOLOGATION')).split(',') 
        case vs.ENV_PRODUCTION:
            versions = str(os.getenv('VERSIONS_PRODUCTION')).split(',')     
        case _:
            pass 
        
    for version in versions:
        display_output(f'starting compile project {LIB_PROJECT} v{version}')
        compile_lib_projects(LIB_PROJECT, version)
        # commit project file?
        display_output(f'ending compile project {LIB_PROJECT} v{version}')
            
        display_output(f'starting compile project {WFRETE4_PROJECT} v{version}')
        compile_wfrete4_projects(WFRETE4_PROJECT, version)
        # commit project file?
        display_output(f'ending compile project {WFRETE4_PROJECT} v{version}')
        
        # Move output files to bin repo...
            
            
        


def compile_delphi():

    set_delphi_compile_env_vars()
    
    delete_dcus(directory)
    
    compile_projects()