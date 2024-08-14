import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import argparse
import logging
import os
from pathlib import Path
from dotenv import load_dotenv
from miscelaneous.logger import get_logger

load_dotenv()

logger = get_logger(__name__)


def send_email(from_email, to_emails, context, subject, content, jenkins_build_url=''):
    sendgrid_api_key = os.getenv('SENDGRID_API_KEY', 'NO SENDGRID_API_KEY WAS INFORMED')

    mail_template = 'mail_error.html' if context=='error' else 'mail_success.html'
    file_path = Path(__file__)
    template_folder = f'{file_path.parent.parent}/templates/{mail_template}'
    
    with open(template_folder, 'r', encoding='utf-8') as file:
        email_body = file.read().replace("%content%", content).replace("%attachment_url%", 
                                                                       f'{jenkins_build_url}consoleText')

    message = Mail(
        from_email=from_email,
        to_emails=to_emails,
        subject=subject,
        html_content=email_body
    )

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
    
    parser.add_argument("-a", 
                        "--attachment_url", 
                        type=str, 
                        help="Jenkins Log URL",
                        required=False,
                        default="")    
    
    args = parser.parse_args()

    send_email(args.from_email, 
               str(args.to_emails).split(","), 
               args.context, 
               args.subject, 
               args.message,
               args.attachment_url)
