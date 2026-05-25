import smtplib
import ssl
import os

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from dotenv import load_dotenv

load_dotenv()


SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT"))

SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

SENDER_NAME = os.getenv("SENDER_NAME")


class Mailer:

    def __init__(self):

        self.server = None

    def connect(self):

        context = ssl.create_default_context()

        # SSL CONNECTION (Port 465)
        self.server = smtplib.SMTP_SSL(
            SMTP_SERVER,
            SMTP_PORT,
            context=context,
            timeout=30
        )

        self.server.login(
            SMTP_USERNAME,
            SMTP_PASSWORD
        )

    def send_email(
        self,
        recipient,
        subject,
        html_content
    ):

        msg = MIMEMultipart("alternative")

        msg["Subject"] = subject

        msg["From"] = (
            f"{SENDER_NAME} <{SMTP_USERNAME}>"
        )

        msg["To"] = recipient

        html_part = MIMEText(
            html_content,
            "html"
        )

        msg.attach(html_part)

        self.server.sendmail(
            SMTP_USERNAME,
            recipient,
            msg.as_string()
        )

    def disconnect(self):

        if self.server:

            self.server.quit()