import Data_Manipulation as dm
import Send_Mail as sm


def updateDashboard(version, source_build, source_qa, enviroment):
    response = False
    try:
        dashboard = ''

        lsFile = dm.listFiles(source_build)
        for r in lsFile:
            if 'dashboard' in r:
                dashboard = r

        # Montando o source das pastas do diretório qa_hml
        dashboard_qa = source_qa + '\Vr' + version + '\\dashboard'

        # Montando o source dos arquivos do diretório qa_local
        source_dashboard_local = source_build + '\\' + dashboard

        # Listando os arquivos contidos na pasta da versão rx
        listdashboard = dm.listFiles(dashboard_qa)

        # Excluindo arquivos antigos da pasta ferx
        dm.removeFiles_2(listdashboard, dashboard_qa)

        dm.extractFiles(source_dashboard_local, dashboard_qa)

        response = True
        return response
    except:
        sm.emailFailUpdateDashboard(version, enviroment)
        return response