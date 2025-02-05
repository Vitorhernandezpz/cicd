import os

import Data_Manipulation as dm
import Send_Mail as sm
import re


#Método responsável por atualizar serviço e api
def updateServiceAndApi(version, source_build, source_qa, enviroment):
    response = False
    try:
        mssql = ''
        oracle = ''
        #Montando o source
        source = source_build + '\Vr' + version

        #Varrendo o diretório e adicionando os nomes dos arquivos em uma lista
        lsFile = dm.listFiles(source)

        # Capturando nome dos zips contendo exe e dic
        # (ambos possuem nomes que mudam diariamente devido ao build)
        for i in lsFile:
            mssql_temp = re.findall('ms-sql\.zip', i)
            oracle_temp = re.findall('oracle\.zip', i)
            if mssql_temp:
                mssql = i
            if oracle_temp:
                oracle = i

        # Montando o source das pastas do diretório qa_hml
        api_qa = source_qa + '\Vr' + version + '\\api'
        srv_qa = source_qa + '\Vr' + version + '\\srv'

        source_bkp = source_qa + '\Vr' + version + '\BKP_Arquivos_Conf'
        webconfig = source_bkp + '\\api\web.config'

        # Montando o source dos arquivos do diretório qa_local
        source_api_local = source + '\WSGKO-DLL.zip'
        source_service_local = source + '\SCF_WIN_SRV_Vr' + version + '.zip'

        # Listando os arquivos contidos na pasta da versão do direto qa_devapp_api
        webservice = dm.listFiles(api_qa)
        service = dm.listFiles(srv_qa)

        # Excluindo arquivos antigos da pasta API no direótirio qa_devapp_api
        dm.removeFiles_1(webservice, api_qa, 'prScf.ini')
        if os.path.exists(source_bkp):
            if os.path.isfile(webconfig):
                dm.copyFile(webconfig, api_qa)

        # Excluindo arquivos antigos da pasta SRV no direótirio qa_devapp_api
        dm.removeFiles_1(service, srv_qa, 'prScf.ini')
        dic_service_qa = srv_qa + '\Dic'
        dm.deleteFolder(dic_service_qa)

        # Realizando a extração e cópia dos arquivos para as devidas pastas no diretório qa_devapp_api
        # Extração WSGKO.dll
        dm.extractFiles(source_api_local, api_qa)
        # Extração SERVIÇO
        dm.extractFiles(source_service_local, srv_qa)

        os.chdir(srv_qa)

        name_service =  dm.listFiles(srv_qa)

        new_name_service = 'SCF_WIN_SRV_Vr' + version + '_' + enviroment + '.exe'
        nameTemp = 'SCF_WIN_SRV_Vr' + version
        for i in name_service:
            if nameTemp in i:
                os.rename(i, new_name_service)

        extract_temp_oracle = ''
        extract_temp_mssql = ''
        # se DIC Oracle
        if version == '678':
            # Extraindo dicionários para pastas temporárias
            source_dic_oracle_local = source + '\\' + oracle
            extract_temp_oracle = source + '\ORACLE'
            dm.extractFiles(source_dic_oracle_local, extract_temp_oracle)
        else:
            # Extraindo dicionários para pastas temporárias
            source_dic_mssql_local = source + '\\' + mssql
            extract_temp_mssql = source + '\MSSQL'
            dm.extractFiles(source_dic_mssql_local, extract_temp_mssql)

        #Se Dic Oracle
        if version == '678':
            # Realizando cópia do dicionário para a pasta SRV no diretório qa_hml
            oracle_temp = extract_temp_oracle + '\Dic'
            dm.copyFolder(oracle_temp, dic_service_qa)
        else:
            # Realizando cópia do dicionário para a pasta SRV no diretório qa_hml
            mssql_temp = extract_temp_mssql + '\Dic'
            dm.copyFolder(mssql_temp, dic_service_qa)

        #Se Dic Oracle
        if version == '678':
            # Excluindo pastas temporárias
            dm.deleteFolder(extract_temp_oracle)
        else:
            # Excluindo pastas temporárias
            dm.deleteFolder(extract_temp_mssql)

        response = True
        return response
    except:
        sm.emailFailUpdateServiceFiles(version, enviroment)
        return response