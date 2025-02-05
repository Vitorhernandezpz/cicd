import Data_Manipulation as dm
import Send_Mail as sm

def updateRX(version, source_build, source_qa, enviroment):
    response = False
    try:
        rx = ''

        lsFile = dm.listFiles(source_build)
        for r in lsFile:
            if 'RX' in r:
                rx = r

        # Montando o source das pastas do diretório qa_hml
        rx_qa = source_qa + '\Vr' + version + '\\ferx'

        # Montando o source dos arquivos do diretório qa_local
        source_rx_local = source_build + '\\' + rx

        # Listando os arquivos contidos na pasta da versão rx
        listrx = dm.listFiles(rx_qa)

        # Excluindo arquivos antigos da pasta ferx
        dm.removeFiles_2(listrx, rx_qa)

        dm.extractFiles(source_rx_local, rx_qa)

        response = True
        return response
    except:
        sm.emailFailUpdateRX(version, enviroment)
        return response
