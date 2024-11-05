import re, os, shutil
import  Data_Manipulation as dm
import Send_Mail as sm
import os, datetime
from datetime import date

username = os.environ['USERNAME']

#Método para verificar a data da última modificação do arquivo
def modificationDate(filename):
    t = os.path.getmtime(filename)
    return datetime.date.fromtimestamp(t)


def copyFilesHomolog(source_initial, source, product, version, release, build, year, month, enviroment):
    # Armazenando data
    current_date = date.today()
    dateFormat = str(current_date)

    current_year = dateFormat[0:4]
    current_month = dateFormat[5:7]

    try:
        # Montando source do Ver-compiladas/Ver-compiladas_producao
        path = source_initial + '\\' + year + '.' + month + '\\' + release + '.' + build + '\\vr' + version + '\dbex'

        pasta_build = source_initial + '\\' + year + '.' + month + '\\' + release + '.' + build

        source_build = source + '\Vr' + version

        source_dashboard = pasta_build + '\Dashboard'

        source_rx = pasta_build + '\RX'

        #rede_source_initial = '\\' + '\\10.6.0.30\Ver-compiladas'

        os.chdir(source_initial)

        # Gerando uma lista com os arquivos encontrados na pasta win
        lsDic = dm.listFiles(path)

        mssql, oracle = '', ''

        # Varrendo a lista de arquivos da pasta win em busca dos zip's de dicionario
        for i in lsDic:
            mssql_temp = re.findall('ms-sql\.zip', i)
            oracle_temp = re.findall('oracle\.zip', i)
            if mssql_temp:
                mssql = i
            if oracle_temp:
                oracle = i

        # Montando source completo (nome dos arquivos)
        mssql_zip = ''
        oracle_zip = ''
        webservice = path + '\WSGKO-DLL.zip'
        service = path + '\SCF_WIN_SRV_Vr' + version + '.zip'

        if version == '678':
            oracle_zip = path + '\\' + oracle
        else:
            mssql_zip = path + '\\' + mssql

        dashboard = source_dashboard + '\dashboard_' + release + '.' + build + '.zip'

        rx_old = ''
        dashboard_old = ''

        path_default = 'C:\\Users' + '\\' + username
        os.chdir(path_default)

        # Realizando as cópias de acordo com o produto informado
        if product == 'service_and_api':
            dm.copyFile(webservice, source_build)
            dm.copyFile(service, source_build)
            if version == '678':
                dm.copyFile(oracle_zip, source_build)
            else:
                dm.copyFile(mssql_zip, source_build)

        elif product == 'completo':
            date_file_rx = ''
            date_file_dashboard = ''
            print('Copiando arquivo: ' + os.path.basename(webservice))
            resp_copy_webservice = dm.copyFile(webservice, source_build)
            if resp_copy_webservice:
                if os.path.exists(resp_copy_webservice):
                    print(os.path.basename(webservice) + ' copiado com sucesso!')
                else:
                    print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(webservice))
                    sm.emailFailSpecificCopyFile(version, enviroment, source, os.path.basename(webservice))

            print('Copiando arquivo: ' + os.path.basename(service))
            resp_copy_service = dm.copyFile(service, source_build)
            if resp_copy_service:
                if os.path.exists(resp_copy_service):
                    print(os.path.basename(service) + ' copiado com sucesso!')
                else:
                    print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(service))
                    sm.emailFailSpecificCopyFile(version, enviroment, source, os.path.basename(service))

            #Se DIC Oracle
            if version == '678':
                print('Copiando arquivo: ' + os.path.basename(oracle_zip))
                resp_copy_dic = dm.copyFile(oracle_zip, source_build)
                if resp_copy_dic:
                    if os.path.exists(resp_copy_dic):
                        print(os.path.basename(oracle_zip) + ' copiado com sucesso!')
                    else:
                        print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(oracle_zip))
                        sm.emailFailSpecificCopyFile(version, enviroment, source, os.path.basename(oracle_zip))
            else:
                print('Copiando arquivo: ' + os.path.basename(mssql_zip))
                resp_copy_dic = dm.copyFile(mssql_zip, source_build)
                if resp_copy_dic:
                    if os.path.exists(resp_copy_dic):
                        print(os.path.basename(mssql_zip) + ' copiado com sucesso!')
                    else:
                        print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(mssql_zip))
                        sm.emailFailSpecificCopyFile(version, enviroment, source, os.path.basename(mssql_zip))

            verify_files = os.listdir(source)
            for i in verify_files:
                if 'RX' in i:
                    rx_old = i
                    source_rx_old = source + '\\' + rx_old
                    date_file_rx = modificationDate(source_rx_old)
                    os.chdir(pasta_build)
                    if date_file_rx != current_date:
                        dm.deleteFile(source_rx_old)
                        if os.path.exists(source_rx):
                            rx_build = source_rx + '\RX_' + release + '.' + build + '.zip'
                            os.chdir(path_default)
                            print('Copiando arquivo: ' + os.path.basename(rx_build))
                            resp_copy_rx = dm.copyFile(rx_build, source)
                            if resp_copy_rx:
                                if os.path.exists(resp_copy_rx):
                                    print(os.path.basename(rx_build) + ' copiado com sucesso!')
                                else:
                                    print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(rx_build))
                                    sm.emailFailRXCopyFile(enviroment, source, os.path.basename(rx_build))

                else:
                    if os.path.exists(source_rx):
                        rx_build = source_rx + '\RX_' + release + '.' + build + '.zip'
                        os.chdir(path_default)
                        print('Copiando arquivo: ' + os.path.basename(rx_build))
                        resp_copy_rx = dm.copyFile(rx_build, source)
                        if resp_copy_rx:
                            if os.path.exists(resp_copy_rx):
                                print(os.path.basename(rx_build) + ' copiado com sucesso!')
                            else:
                                print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(rx_build))
                                sm.emailFailRXCopyFile(enviroment, source, os.path.basename(rx_build))

                if 'dashboard' in i:
                    dashboard_old = i
                    source_dashboard_old = source + '\\' + dashboard_old
                    date_file_dashboard = modificationDate(source_dashboard_old)
                    if date_file_dashboard != current_date:
                        dm.deleteFile(source_dashboard_old)
                        os.chdir(path_default)
                        print('Copiando arquivo: ' + os.path.basename(dashboard))
                        resp_copy_dashboard = dm.copyFile(dashboard, source)
                        if resp_copy_dashboard:
                            if os.path.exists(resp_copy_dashboard):
                                print(os.path.basename(dashboard) + ' copiado com sucesso!')
                            else:
                                print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(dashboard))
                                sm.emailFailDashboardCopyFile(enviroment, source, os.path.basename(dashboard))

                else:
                    os.chdir(path_default)
                    print('Copiando arquivo: ' + os.path.basename(dashboard))
                    resp_copy_dashboard = dm.copyFile(dashboard, source)
                    if resp_copy_dashboard:
                        if os.path.exists(resp_copy_dashboard):
                            print(os.path.basename(dashboard) + ' copiado com sucesso!')
                        else:
                            print('ATENÇÃO! Falha ao copiar o arquivo: ' + os.path.basename(dashboard))
                            sm.emailFailDashboardCopyFile(enviroment, source, os.path.basename(dashboard))

        path_default = 'C:\\Users' + '\\' + username
        os.chdir(path_default)

    except:
        sm.emailFailCopyFiles(version, enviroment, source)