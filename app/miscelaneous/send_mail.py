import os
import base64
import requests
from requests.auth import HTTPBasicAuth
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
import argparse
import os
from pathlib import Path
from dotenv import load_dotenv
import logging

logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S')

load_dotenv()

logger = logging.getLogger(__name__)


def get_log_content(build_url):
    try:
        response = requests.get(url=f"{build_url}consoleText",
                                auth=HTTPBasicAuth(os.getenv("JENKINS_API_USER"),
                                                   os.getenv("JENKINS_API_TOKEN")))
        response.raise_for_status() 
        data = response.text
        file_name = "console.log"

        bytes_content = data.encode('utf-8')
        base64_content = base64.b64encode(bytes_content).decode('utf-8')

        attachment = Attachment(
            FileContent(base64_content),
            FileName(file_name),
            FileType('text/csv'),
            Disposition('attachment')
        )
        return attachment
    except Exception as e:
        raise Exception(f'Error trying to send email. Message: {e}')
        



def send_email(from_email, to_emails, context, subject, content, build_url=""):
    sendgrid_api_key = os.getenv('SENDGRID_API_KEY', 'NO SENDGRID_API_KEY WAS INFORMED')

    if context == 'success_compilation':
        mail_template = 'mail_success_compilation.html'
    elif context == 'success':
        mail_template = 'mail_success.html'
    elif context == 'warning':
        mail_template = 'mail_notification.html'
    else:
        mail_template = 'mail_error.html'

    file_path = Path(__file__)
    template_folder = f'{file_path.parent.parent}/templates/{mail_template}'

    with open(template_folder, 'r', encoding='utf-8') as file:
        email_body = file.read().replace("%content%", content)

    message = Mail(
        from_email=from_email,
        to_emails=to_emails,
        subject=subject,
        html_content=email_body
    )
    
    if build_url != "":
        message.attachment = get_log_content(build_url)

    try:
        sg = SendGridAPIClient(sendgrid_api_key)
        response = sg.send(message)
        logger.info(f"Status Code: {response.status_code}")
        logger.info(f"Body: {response.body}")
        logger.info(f"Headers: {response.headers}")
    except Exception as e:
        message = f"Error trying to send email: {e}"
        logger.error(message)
        raise AssertionError(message)



if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("-f",
                        "--from_email",
                        type=str,
                        help="From email",
                        required=True)

    parser.add_argument("-t",
                        "--to_emails",
                        type=str,
                        help="Emails to send",
                        required=True)

    parser.add_argument("-c",
                        "--context",
                        type=str,
                        help="Email context",
                        choices=['error', 'success'],
                        required=True)

    parser.add_argument("-s",
                        "--subject",
                        type=str,
                        help="Subject",
                        required=True)

    parser.add_argument("-m",
                        "--message",
                        type=str,
                        help="Message in text format",
                        required=True)

    parser.add_argument("-b",
                        "--build_url",
                        type=str,
                        help="Jenkins build URL",
                        required=False,
                        default="")

    args = parser.parse_args()

    send_email(args.from_email,
               str(args.to_emails).split(","),
               args.context,
               args.subject,
               args.message,
               args.build_url)
