from datetime import date
import Controller_Services as cs
import Controller_Pool as cp
import Update_Service_and_API as up
import os, datetime, sys
import Send_Mail as sm
import  Data_Manipulation as dm
from configparser import ConfigParser
from Copy_Files_Ver_compiladas import copyFilesHomolog
import Update_FrontEnd_RX as ufr
import Update_Dashboard as ud
import UAC as uac

#Variáveis que recebem parâtros do sistema
section = 'homologacao'
product = 'completo'
enviroment = 'qa_hml'

#alterado pois estava dando list of range
# section = sys.argv[1]
# product = sys.argv[2]
# enviroment = sys.argv[3]


#Carregando informações do arquivo .ini
source_ini = 'C:\Jenkins\jobs\Arquivos_ini'
config_ini = source_ini + '\config.ini'


#Instancia do ConfigParser
config = ConfigParser()

#Lendo arquivo .ini
config.read(config_ini)

#Armazenando valores do .ini
release = config.get(section, 'release')
build_version = config.get(section, 'build_version')
action = config.get(section, 'action')
source_initial = config.get(section, 'source_initial')
source_build = config.get(section, 'source_build')
source_enviroment = config.get(section, 'source_enviroment')
ini_files = config.get(section, 'ini_files')

#Armazenando data
current_date = date.today()
dateFormat = str(current_date)

current_year = dateFormat[0:4]
current_month = dateFormat[5:7]

services_ini = ini_files + '\\servicos.txt'
pools_ini = ini_files + '\pools.txt'

resp_update_portal = False

source_QA = source_enviroment + '\\' + enviroment

#Método para verificar a data da última modificação do arquivo
def modificationDate(filename):
    t = os.path.getmtime(filename)
    return datetime.date.fromtimestamp(t)


#Método principal
def main():
    resp_service_and_api = False
    resp_service = False

    cp.controllerPools(action, enviroment, pools_ini)

    versoes_ini = source_ini + '\\versoes_' + enviroment + '.txt'

    versoes = dm.readIni(versoes_ini)

    current_date = date.today()

    for v in versoes:
        version = v

        # Montando o source
        source = source_build + '\Vr' + version

        dm.createFolder(source)

        lsFile = dm.listFiles(source)

        dm.removeFiles_2(lsFile, source)

        copyFilesHomolog(source_initial, source_build, product, version, release, build_version, current_year, current_month, enviroment)

        ws = source_build + '\Vr' + version + '\WSGKO-DLL.zip'
        srv = source_build + '\Vr' + version + '\SCF_WIN_SRV_Vr' + version + '.zip'
        date_file_ws  = modificationDate(ws)
        date_file_srv = modificationDate(srv)
        if (date_file_ws == current_date) and (date_file_srv == current_date):
            uac.updateToAdmin()
            if uac.is_admin():
                # Atualiza Serviço e API
                if product == 'service_and_api':
                    if action == 'stop':
                        resp_service = cs.controllerService(action, enviroment, services_ini, version)
                        if resp_service:
                            resp_service_and_api = up.updateServiceAndApi(version, source_build, source_QA, enviroment)
                            cs.controllerService('start', enviroment, services_ini, version)
                            if resp_service_and_api == True:
                                sm.emailUpdateServiceAndAPI(enviroment, version)
                        else:
                            sm.emailFailStopServiceAndUpdateFiles(version, enviroment)
                elif product == 'completo':
                    if action == 'stop':
                        resp_service = cs.controllerService(action, enviroment, services_ini, version)
                        if resp_service:
                            resp_service_and_api = up.updateServiceAndApi(version, source_build, source_QA, enviroment)
                            if resp_service_and_api == True:
                                sm.emailUpdateServiceAndAPI(enviroment, version)
                        else:
                            sm.emailFailStopServiceAndUpdateFiles(version, enviroment)

                        verify_files = os.listdir(source_build)

                        for i in verify_files:
                            if 'RX' in i:
                               rx_temp = i
                               rx_build = source_build + '\\' + rx_temp
                               date_rx = modificationDate(rx_build)
                               if (date_rx == current_date):
                                   resp_rx = ufr.updateRX(version, source_build, source_QA, enviroment)
                                   if resp_rx == True:
                                    sm.emailSuccessUpdateRX(enviroment, version)

                            if 'dashboard' in i:
                                dashboard_temp = i
                                dashboard_build = source_build + '\\' + dashboard_temp
                                date_dashboard = modificationDate(dashboard_build)
                                if (date_dashboard == current_date):
                                    resp_dashboard = ud.updateDashboard(version, source_build, source_QA, enviroment)
                                    if resp_dashboard == True:
                                        sm.emailSuccessUpdateDashboard(enviroment, version)

                        resp_service = cs.controllerService('start', enviroment, services_ini, version)
        else:
            sm.emailFailVerifyCurrentFile()
            if enviroment == 'qa_hml':
                sm.emailFailUpdateQA(enviroment, current_date)

    cp.controllerPools('start', enviroment, pools_ini)

    if enviroment == 'qa_hml':
        sm.emailSuccessUpdateQA(enviroment, current_date)
    elif enviroment == 'sup_hml':
        sm.emailSuccessUpdateSUP(enviroment, current_date)


    if enviroment == 'qa_hml':
        index = dm.findString(config_ini, 'build_version')
        build_increment = str(int(build_version) + 1)
        new_string = 'build_version = ' + build_increment
        dm.updateLine(config_ini, index, new_string)


if __name__ == "__main__":
    main()