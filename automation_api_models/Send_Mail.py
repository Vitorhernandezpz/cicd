import mimetypes
import smtplib
from datetime import date
from email import encoders
from email.mime.audio import MIMEAudio
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import os

# Informações de envio
fromaddr = "compilador@senior.com.br"
toaddr = 'debora.silva@gko.com.br'
api_key = os.getenv('SENDGRID_API_KEY')

#Método responsável pela conexão com servidor de email
def smtpConection(message):
    # Preparação de conexão com o servidor de email
    server = smtplib.SMTP('smtp.sendgrid.net:587')
    server.starttls()
    server.login('apikey', api_key)	

    # Envio do email
    server.sendmail(fromaddr, toaddr.split(','), message)

    # Finalização da conexão
    server.quit()

    print('\nEmail enviado com sucesso!')


#Método responsável por estruturar o email
def structureMail(fromaddr, toaddr, subject, body):
    msg = MIMEMultipart()

    msg['From'] = fromaddr
    msg['To'] = toaddr

    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    message = msg.as_string()

    return message


#Método responsável por adicionar anexos ao email
def addAttachment(msg,file):
    local = str(file)

    namefile = os.path.basename(local)

    ctype, encoding = mimetypes.guess_type(local)

    if ctype is None or encoding is not None:
        ctype = 'application/octet-stream'

    maintype, subtype = ctype.split('/', 1)

    if maintype == 'text':
        with open(local) as f:
            mime = MIMEText(f.read(), _subtype=subtype)

    elif maintype == 'image':
        with open(local, 'rb') as f:
            mime = MIMEImage(f.read(), _subtype=subtype)

    elif maintype == 'audio':
        with open(local, 'rb') as f:
            mime = MIMEAudio(f.read(), _subtype=subtype)

    else:
        with open(local, 'rb') as f:
            mime = MIMEBase(maintype, subtype)
            mime.set_payload(f.read())

        encoders.encode_base64(mime)

    mime.add_header('Content-Disposition', 'attachment', filename=local.replace(local, namefile))

    msg.attach(mime)


#email teste de API
def emailExecuteTestIntegration(file):
    try:
        msg = MIMEMultipart()

        remetent = 'compilador@senior.com.br'
        destinatary = 'desenvolvedores@gko.com.br,qa@gko.com.br'

        msg['From'] = remetent
        msg['To'] = destinatary

        #Mensagem
        msg['Subject'] = "Log de execução do teste da API"
        body = "Segue o log do teste da API\n\nhttp://gf.gko.com.br/result_test/teste_api.html"

        msg.attach(MIMEText(body, 'plain', 'utf8'))

        # Adicionando mensagem e anexo
        addAttachment(msg, file)

        # Preparação de conexão com o servidor de email
        server = smtplib.SMTP('smtp.sendgrid.net:587')
        server.starttls()
        server.login('apikey', 'SG.xxxx')
        raw = msg.as_string()

        # Envio do email
        server.sendmail(remetent, destinatary.split(','), raw)

        # Finalização de conexão com o servidor
        server.quit()

        print('\nEmail enviado com sucesso!')

    except:
        print("\nErro ao enviar email")


#Método responsável por envio de email OK informando o status da operação
def emailSuccessfulStopStartService(action, enviroment, version):
    try:
        subject = ''
        body = ''

        #Altera assunto e corpo do email mediante operação realizada
        if action == 'stop':
            subject = "Serviço GKO(Vr" + version + ") PARADO - Atualização do Ambiente (" + enviroment + ")"
            body = "Serviço GKO(Vr" + version + ") está parado no momento aguardando a atualização do ambiente, para que possa ser inicializado novamente."

        else:
            subject = "Serviço GKO(Vr" + version + ") STARTADO - Atualização do Ambiente (" + enviroment + ")"
            body = "O serviço GKO(Vr" + version + ") está ativo."

        message_text = structureMail(fromaddr, toaddr,subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por envio de email OK informando o status da operação
def emailSuccessfulStopStartPool(action, enviroment):
    try:
        subject = ''
        body = ''

        #Altera assunto e corpo do email mediante operação realizada
        if action == 'stop':
            subject = "Pool de Aplicativos (PARADO) - Atualização do Ambiente (" + enviroment + ")"
            body = "O Pool de Aplicativos está parado no momento aguardando a atualização do ambiente, para que possa ser inicializados novamente."

        else:
            subject = "Pool de Aplicativos (STARTADO) - Atualização do Ambiente (" + enviroment + ")"
            body = "O Pool de Aplicativos está ativo."

        message_text = structureMail(fromaddr, toaddr,subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de falha informando qual a operação realizada e envio de anexo
def emailFailService(fail, action, enviroment):
    try:
        msg = MIMEMultipart()

        msg['From'] = fromaddr
        msg['To'] = toaddr

        # Altera assunto e corpo do email mediante operação realizada
        if action == 'stop':
            msg['Subject'] = "Problema ao parar serviço(s) no ambiente de (" + enviroment + ")"
            body = "um ou mais serviço(s) não conseguiu(rão) ser interrompido(s).\\nEm anexo, segue arquivo com o(s) nome(s) do(s) serviço(s)"
        else:
            msg['Subject'] = "Problema ao iniciar serviço(s) no ambiente de (" + enviroment + ")"
            body = "um ou mais serviço(s) não conseguiu(rão) ser iniciado(s).\\nEm anexo, segue arquivo com o(s) nome(s) do(s) serviço(s)"

        msg.attach(MIMEText(body, 'plain', 'utf8'))

        # Adicionando mensagem e anexo
        addAttachment(msg, fail)

        # Preparação de conexão com o servidor de email
        server = smtplib.SMTP('smtp.sendgrid.net:587')
        server.starttls()
        server.login('apikey', 'SG.xxxx')
        raw = msg.as_string()

        # Envio do email
        server.sendmail(fromaddr, toaddr, raw)

        # Finalização de conexão com o servidor
        server.quit()

        print('\nEmail enviado com sucesso!')

    except:
        print("\nErro ao enviar email")


#Método envia email caso não seja encontrado arquivo da compilação atual na pasta CompilacaoDiaria
def emailFailVerifyCurrentFile():
    current_date = date.today()
    try:
        subject = "Arquivos da compilação do dia " + str(current_date) + " não foram localizados na pasta C:\CompilacaoDiaria"
        body = "Não foi possível localizar os arquivos da compilação da data atual."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por informar atualização do ambiente QA
def emailSuccessUpdateSUP(enviroment, currentDate):
    fromaddr = 'compilador@senior.com.br'
    toaddr = 'debora.silva@gko.com.br'

    try:
        subject = "Ambiente " + enviroment + " atualizado - " + str(currentDate)
        body = "Ambiente " + enviroment + " foi atualizado com sucesso!"

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por informar atualização do ambiente QA
def emailSuccessUpdateQA(enviroment, currentDate):
    fromaddr = 'compilador@senior.com.br'
    toaddr = 'debora.silva@gko.com.br'

    try:
        subject = "Ambiente " + enviroment + " atualizado - " + str(currentDate)
        body = "Ambiente " + enviroment + " foi atualizado com sucesso!"

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")



#Método responsável por informar falha na atualização do ambiente QA
def emailFailUpdateQA(enviroment, currentDate):
    fromaddr = 'compilador@senior.com.br'
    toaddr = 'debora.silva@gko.com.br'

    try:
        subject = "Falha na atualização do ambiente " + enviroment + " Data: " + str(currentDate)
        body = "Ambiente " + enviroment + " não foi atualizado!"

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")



#Método responsável por informar atualização do ambiente RX
def emailSuccessUpdateRX(enviroment, version):
    fromaddr = 'compilador@senior.com.br'
    toaddr = ''

    if enviroment == 'qa_hml':
        toaddr = 'debora.silva@gko.com.br'
    else:
        toaddr = 'debora.silva@gko.com.br'

    try:
        subject = "Ambiente RX (Vr" + version + ") atualizado - " + enviroment
        body = "Ambiente " + enviroment + " - (Vr" + version + ") foi atualizado com novo pacote RX."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por informar atualização do ambiente Dashboard
def emailSuccessUpdateDashboard(enviroment, version):
    try:
        subject = "Ambiente Dashboard (Vr" + version + ") atualizado - " + enviroment
        body = "Ambiente " + enviroment + " - (Vr" + version + ") foi atualizado com novo pacote Dashboard."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de arquivo não encontrado
def emailFileNotFound(filename, path):
    current_date = date.today()
    try:
        subject = "O arquivo " + filename + " de " + str(current_date) + " não encontrado"
        body = "Não foi possível localizar o arquivo " + filename + " em: " + path + " da compilação da data atual."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de atualização do portal
def emailUpdateServiceAndAPI(enviroment, version):
    try:
        subject = "Serviço e API (Vr" + version + ") atualizados - " + enviroment
        body = "O ambiente: " + enviroment  + " na versão: " + version + " se encontra atualizado."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de falha informando qual a operação realizada e envio de anexo
def emailFailPool(fail, action):
    try:
        msg = MIMEMultipart()

        msg['From'] = fromaddr
        msg['To'] = toaddr

        # Altera assunto e corpo do email mediante operação realizada
        if action == 'stop':
            msg['Subject'] = "Problema ao parar pool(s) no ambiente de QA"
            body = "um ou mais pool(s) não conseguiu(rão) ser interrompido(s).\\nEm anexo, segue arquivo com o(s) nome(s) do(s) pool(s)"
        else:
            msg['Subject'] = "Problema ao iniciar pool(s) no ambiente de QA"
            body = "um ou mais pool(s) não conseguiu(rão) ser iniciado(s).\\nEm anexo, segue arquivo com o(s) nome(s) do(s) pool(s)"

        msg.attach(MIMEText(body, 'plain', 'utf8'))

        # Adicionando mensagem e anexo
        addAttachment(msg, fail)

        # Preparação de conexão com o servidor de email
        server = smtplib.SMTP('smtp.sendgrid.net:587')
        server.starttls()
        server.login('apikey', 'SG.xxxx')
        raw = msg.as_string()

        # Envio do email
        server.sendmail(fromaddr, toaddr, raw)

        # Finalização de conexão com o servidor
        server.quit()

        print('\nEmail enviado com sucesso!')

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de falha na operação
def emailFailUpdateRX(version, enviroment):
    try:
        toaddr = ''
        if enviroment == 'qa_hml':
            toaddr = 'debora.silva@gko.com.br'
        else:
            toaddr = 'debora.silva@gko.com.br'

        subject = "Falha ao atualizar a pasta FERX da versão:" + version + " do ambiente - " + enviroment
        body = "Não foi possível extrair os arquivos do RX para a pasta FERX."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de falha na operação
def emailFailUpdateDashboard(version, enviroment):
    try:
        subject = "Falha ao atualizar a pasta DASHBOARD da versão:" + version + " do ambiente - " + enviroment
        body = "Não foi possível extrair os arquivos do dashboard para a pasta DASHBOARD."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de falha na operação
def emailFailUpdateServiceFiles(version, enviroment):
    try:
        subject = "Falha ao atualizar arquivos da pasta SRV - Vr" + version + " do ambiente" + enviroment + " - (Ambiente QA)"
        body = "Problema ao tentar excluir os arquivos antigos e adicionar os novos."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável por enviar email de falha na operação
def emailFailStopServiceAndUpdateFiles(version, enviroment):
    try:
        subject = "Atenção! Não foi possível parar o Serviço da versão: " + version + " do ambiente: " + enviroment
        body = "Devido a problemas em parar o serviço, não foi possível atualizar os arquivos da pasta SRV. Necessário intervenção manual para atualizar a pasta. \nOBS: Verificar também a pasta API."

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável pelo envio de email de falha na cópia de arquivos
def emailFailCopyFiles(version, enviroment, source_build):
    try:
        subject = "Falha ao copiar arquivos de Ver-compiladas da versão: " + version +  " para o ambiente: (" + enviroment + ")"
        body = "Não foi possível realizar a cópia dos arquivos da versão: " + version + " para a pasta: " + source_build

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável pelo envio de email de falha na cópia de arquivos
def emailFailSpecificCopyFile(version, enviroment, source, nameFile):
    try:
        subject = "Falha ao copiar o arquivo ("+nameFile +") de Ver-compiladas da versão: " + version +  " para o ambiente: (" + enviroment + ")"
        body = "Não foi possível realizar a cópia dos arquivos da versão: " + version + " para a pasta: " + source + '\\Vr' + version

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável pelo envio de email de falha na cópia de arquivos
def emailFailRXCopyFile(enviroment, source, nameFile):
    try:
        subject = "Falha ao copiar o arquivo ("+nameFile +") de Ver-compiladas para o ambiente: (" + enviroment + ")"
        body = "Não foi possível realizar a cópia dos arquivos do RX para a pasta: " + source

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")


#Método responsável pelo envio de email de falha na cópia de arquivos
def emailFailDashboardCopyFile(enviroment, source, nameFile):
    try:
        subject = "Falha ao copiar o arquivo ("+nameFile +") de Ver-compiladas para o ambiente: (" + enviroment + ")"
        body = "Não foi possível realizar a cópia dos arquivos do Dashboard para a pasta: " + source

        message_text = structureMail(fromaddr, toaddr, subject, body)

        smtpConection(message_text)

    except:
        print("\nErro ao enviar email")
