import email
import os
import smtplib
import imaplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
 from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()
ruff --fix

class EmailClient:
    """Класс для работы с электронной почтой через Gmail."""

    def __init__(
        self,
        login: str,
        password: str,
        smtp_server: str = "smtp.gmail.com",
        imap_server: str = "imap.gmail.com",
        smtp_port: int = 587
    ):
        self.login = login
        self.password = password
        self.smtp_server = smtp_server
        self.imap_server = imap_server
        self.smtp_port = smtp_port
        self._smtp_connection = None
        self._imap_connection = None

    def __enter__(self) -> 'EmailClient':
        """Вход в контекстный менеджер."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Выход из контекстного менеджера.
        Закрытие всех активных соединений.
        """
        if self._smtp_connection:
            self._smtp_connection.quit()
            self._smtp_connection = None
        if self._imap_connection:
            self._imap_connection.logout()
            self._imap_connection = None

    def _connect_smtp(self) -> None:
        """Устанавка соединения с SMTP сервером."""

        self._smtp_connection = smtplib.SMTP(self.smtp_server, self.smtp_port)
        self._smtp_connection.ehlo()
        self._smtp_connection.starttls()
        self._smtp_connection.ehlo()
        self._smtp_connection.login(self.login, self.password)

    def _close_smtp(self) -> None:
        """Закрытие соединения с SMTP сервером."""

        if self._smtp_connection:
            self._smtp_connection.quit()
            self._smtp_connection = None

    def send_email(
        self,
        subject: str,
        message: str,
        recipients: List[str],
        from_email: Optional[str] = None
    ) -> None:
        """Отправка письма"""

        msg = MIMEMultipart()
        msg['From'] = from_email or self.login
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = subject
        msg.attach(MIMEText(message))

        with smtplib.SMTP(self.smtp_server, self.smtp_port) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.ehlo()
            smtp.login(self.login, self.password)
            smtp.sendmail(
                from_email or self.login,
                recipients,
                msg.as_string()
            )

    def receive_email(
        self,
        subject_filter: Optional[str] = None,
        folder: str = "inbox"
    ) -> List[email.message.Message]:
        """Получение письма"""

        with imaplib.IMAP4_SSL(self.imap_server) as imap:
            imap.login(self.login, self.password)
            imap.list()
            imap.select(folder)
            criterion = f'(HEADER Subject "{subject_filter}")' if subject_filter else 'ALL'
            result, data = imap.uid('search', None, criterion)

            if not data[0]:
                return []

            messages = []
            latest_email_uid = data[0].split()[-1]
            result, data = imap.uid('fetch', latest_email_uid, '(RFC822)')
            raw_email = data[0][1]
            email_message = email.message_from_bytes(raw_email)
            messages.append(email_message)

            return messages


if __name__ == "__main__":
    EMAIL_LOGIN = os.getenv("EMAIL_LOGIN")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
    EMAIL_SMTP_SERVER = os.getenv("EMAIL_SMTP_SERVER", "smtp.gmail.com")
    EMAIL_IMAP_SERVER = os.getenv("EMAIL_IMAP_SERVER", "imap.gmail.com")
    EMAIL_SMTP_PORT = int(os.getenv("EMAIL_SMTP_PORT", "587"))
    EMAIL_SUBJECT = os.getenv("EMAIL_SUBJECT", "Тема письма")
    EMAIL_MESSAGE = os.getenv("EMAIL_MESSAGE", "Текст сообщения")
    EMAIL_RECIPIENTS = os.getenv("EMAIL_RECIPIENTS", "vasya@email.com,petya@email.com").split(",")
    EMAIL_SUBJECT_FILTER = os.getenv("EMAIL_SUBJECT_FILTER", "Тема письма")

    if not EMAIL_LOGIN or not EMAIL_PASSWORD:
        print("Ошибка: переменные окружения EMAIL_LOGIN и EMAIL_PASSWORD не установлены")
        print("Создайте файл .env с данными:")
        print("  EMAIL_LOGIN=your_email@gmail.com")
        print("  EMAIL_PASSWORD=your_app_password")
        print("  EMAIL_SUBJECT=Тема письма")
        print("  EMAIL_MESSAGE=Текст сообщения")
        print("  EMAIL_RECIPIENTS=email1@example.com,email2@example.com")
        exit(1)

    with EmailClient(
        login=EMAIL_LOGIN,
        password=EMAIL_PASSWORD,
        smtp_server=EMAIL_SMTP_SERVER,
        imap_server=EMAIL_IMAP_SERVER,
        smtp_port=EMAIL_SMTP_PORT
    ) as client:
        client.send_email(
            subject=EMAIL_SUBJECT,
            message=EMAIL_MESSAGE,
            recipients=EMAIL_RECIPIENTS
        )

        emails = client.receive_email(subject_filter=EMAIL_SUBJECT_FILTER)
        for email_msg in emails:
            print(email_msg)
