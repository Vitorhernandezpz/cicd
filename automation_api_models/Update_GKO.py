import Data_Manipulation as dm
import Send_Mail as sm
import re

#Método para atualizar GKO Windows para teste eventual
def updateGKOEventual(version, source_build_eventual):
    mssql = ''
    oracle = ''
    try:
        source = source_build_eventual + '\\vr' + version + '\win'

        # Varrendo o diretório e adicionando os nomes dos arquivos em uma lista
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

        mssql_qa = source + '\DicSQL_DBEX'
        oracle_qa = source + '\DicORACLE_DBEX'
        dm.deleteFolder(mssql_qa)
        dm.deleteFolder(oracle_qa)

        # Extraindo dicionários para pastas temporárias
        source_dic_mssql_local = source + '\\' + mssql
        source_dic_oracle_local = source + '\\' + oracle
        extract_temp_mssql = source + '\MSSQL'
        extract_temp_oracle = source + '\ORACLE'
        dm.extractFiles(source_dic_mssql_local, extract_temp_mssql)
        dm.extractFiles(source_dic_oracle_local, extract_temp_oracle)

        #excluindo .zip
        lstZip = dm.listFiles(source)
        dm.removeFiles_2(lstZip,source)

        # Cópia do executável e dicionários
        gko = extract_temp_mssql + '\PRScf.exe'
        mssql_temp = extract_temp_mssql + '\Dic'
        oracle_temp = extract_temp_oracle + '\Dic'

        # Realizando cópia do exe GKO e dicionários para suas respectivas pastas no diretório qa_hml
        dm.copyFile(gko, source)
        dm.copyFolder(mssql_temp, mssql_qa)
        dm.copyFolder(oracle_temp, oracle_qa)

        # Excluindo pastas temporárias
        dm.deleteFolder(extract_temp_mssql)
        dm.deleteFolder(extract_temp_oracle)

    except:
        sm.emailFailOperation()


def updateGko(version, source_build, source_QA):
    mssql = ''
    oracle = ''

    try:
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

        # Montando o source das pastas do diretório qa
        win_qa = source_QA + '\Vr' + version + '\\win'

        # Listando os arquivos contidos na pasta da versão do direto qa_hml
        gkoWin = dm.listFiles(win_qa)

        # Excluindo arquivos antigos da pasta WIN no direótirio qa_hml
        dm.removeFiles_1(gkoWin, win_qa, 'prScf.ini')
        mssql_qa = win_qa + '\DicSQL_DBEX'
        oracle_qa = win_qa + '\DicORACLE_DBEX'
        dm.deleteFolder(mssql_qa)
        dm.deleteFolder(oracle_qa)

        # Extraindo dicionários para pastas temporárias
        source_dic_mssql_local = source + '\\' + mssql
        source_dic_oracle_local = source + '\\' + oracle
        extract_temp_mssql = source + '\MSSQL'
        extract_temp_oracle = source + '\ORACLE'
        dm.extractFiles(source_dic_mssql_local, extract_temp_mssql)
        dm.extractFiles(source_dic_oracle_local, extract_temp_oracle)

        # Cópia do executável e dicionários
        gko = extract_temp_mssql + '\PRScf.exe'
        mssql_temp = extract_temp_mssql + '\Dic'
        oracle_temp = extract_temp_oracle + '\Dic'

        # Realizando cópia do exe GKO e dicionários para suas respectivas pastas no diretório qa_hml
        dm.copyFile(gko, win_qa)
        dm.copyFolder(mssql_temp, mssql_qa)
        dm.copyFolder(oracle_temp, oracle_qa)

        # Excluindo pastas temporárias
        dm.deleteFolder(extract_temp_mssql)
        dm.deleteFolder(extract_temp_oracle)

    except:
        sm.emailFailOperation()