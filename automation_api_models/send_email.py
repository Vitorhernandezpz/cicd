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


fromaddr = "compilador@senior.com.br"
toaddr = 'bruno.coutinho@gko.com.br'
api_key = os.getenv('SENDGRID_API_KEY')



def smtpConection(message):
    server = smtplib.SMTP('smtp.sendgrid.net:587')
    server.starttls()
    server.login('apikey', api_key)	

    server.sendmail(fromaddr, toaddr.split(','), message)

    server.quit()

    print('\nEmail enviado com sucesso!')


def structureMail(fromaddr, toaddr, subject, body):
    msg = MIMEMultipart()

    msg['From'] = fromaddr
    msg['To'] = toaddr

    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    message = msg.as_string()

    return message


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

        addAttachment(msg, file)

        server = smtplib.SMTP('smtp.sendgrid.net:587')
        server.starttls()
        server.login('apikey', api_key)
        raw = msg.as_string()


        server.sendmail(remetent, destinatary.split(','), raw)

        server.quit()

        print('\nEmail enviado com sucesso!')

    except:
        print("\nErro ao enviar email")



