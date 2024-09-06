from dotenv import load_dotenv
import os
import argparse
from builder.setup.validate_settings import (
    ENV_EVENTUAL,
    ENV_HOMOLOG,
    ENV_PRODUCTION,
    validate_basic_infos,
    validade_infos_homologation_compile,
    validate_infos_production_compile,
    validade_infos_eventual_compile)
from builder.version_control.gitlab import (
    clone,
    checkout,
    pull,
    restore
)

from builder.setup.delphi import check_delphi_files
from builder.runners.delphi import compile_delphi
from builder.runners.dictionary import create_dictionary
    


STEP_01_VALIDATE_SETTINGS = 'validate_settings'
STEP_02_GITLAB_OPERATIONS = 'gitlab_operations'
STEP_03_DELPHI_SETUP = 'delphi_setup'
STEP_04_DELPHI_RUN = 'delphi_run'
STEP_05_CREATE_DICTONARY = 'create_dictonary'

load_dotenv()



def validate_settings():   
    validate_basic_infos()
    
    if os.getenv('ENVIRONMENT') == ENV_HOMOLOG:
        validade_infos_homologation_compile()
        
    if os.getenv('ENVIRONMENT') == ENV_EVENTUAL:
        validade_infos_eventual_compile()
        
    if os.getenv('ENVIRONMENT') == ENV_PRODUCTION:
        validate_infos_production_compile()      
    


def gitlab_operations():
    clone()
    checkout()
    restore()
    pull()
    # git log -1


def delphi_setup():
    check_delphi_files()
    
def delphi_run():
    compile_delphi()    



if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    
    parser.add_argument("-e", 
                        "--environment", 
                        type=str, 
                        help="Environment to build",
                        choices=[ENV_HOMOLOG, ENV_PRODUCTION, ENV_EVENTUAL],
                        required=True)
    
    parser.add_argument("-s", 
                        "--step", 
                        type=str, 
                        help="Step to run",
                        choices=[STEP_01_VALIDATE_SETTINGS,
                                 STEP_02_GITLAB_OPERATIONS,
                                 STEP_03_DELPHI_SETUP,
                                 STEP_04_DELPHI_RUN,
                                 STEP_05_CREATE_DICTONARY],
                        required=True)    
    args = parser.parse_args()
    
    os.environ['ENVIRONMENT'] = args.environment
    
    if args.step == STEP_01_VALIDATE_SETTINGS:
        validate_settings()
        
    if args.step == STEP_02_GITLAB_OPERATIONS:
        gitlab_operations() 
        
    if args.step == STEP_03_DELPHI_SETUP:
        delphi_setup()       
        
    if args.step == STEP_04_DELPHI_RUN:
        delphi_run()     

    if args.step == STEP_05_CREATE_DICTONARY:
        create_dictionary()

