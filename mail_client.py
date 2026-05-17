import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional


class MailClient:
    """
    Почтовый клиент для отправки и получения писем через SMTP и IMAP.

    Поддерживает:
    - отправку текстовых писем
    - получение последнего письма с фильтрацией по теме
    """

    def __init__(
        self,
        email_address: str,
        password: str,
        smtp_server: str = "smtp.gmail.com",
        imap_server: str = "imap.gmail.com",
        smtp_port: int = 587,
    ) -> None:
        """
        Инициализация почтового клиента.

        Args:
            email_address (str): Email-адрес пользователя, используемый для авторизации.
            password (str): Пароль или app password для доступа к почтовому аккаунту.
            smtp_server (str): Адрес SMTP-сервера для отправки писем.
                По умолчанию используется Gmail SMTP сервер.
            imap_server (str): Адрес IMAP-сервера для получения писем.
                По умолчанию используется Gmail IMAP сервер.
            smtp_port (int): Порт SMTP-сервера.
                Обычно 587 (TLS).
        """
        self.email_address: str = email_address
        self.password: str = password
        self.smtp_server: str = smtp_server
        self.imap_server: str = imap_server
        self.smtp_port: int = smtp_port

    def send_email(
        self,
        recipients: list[str],
        subject: str,
        message: str,
    ) -> None:
        """
        Отправка электронного письма одному или нескольким получателям.

        Args:
            recipients (list[str]): Список email-адресов получателей.
                Например: ["user1@mail.com", "user2@mail.com"]
            subject (str): Тема письма.
                Отображается в заголовке письма.
            message (str): Текст письма.
                Основное содержимое сообщения (plain text).
        """
        msg = MIMEMultipart()
        msg["From"] = self.email_address
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = subject

        msg.attach(MIMEText(message, "plain"))

        with smtplib.SMTP(self.smtp_server, self.smtp_port) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.ehlo()

            smtp.login(self.email_address, self.password)
            smtp.sendmail(self.email_address, recipients, msg.as_string())

    def get_latest_email(
        self,
        subject_filter: Optional[str] = None,
        mailbox: str = "inbox",
    ) -> Optional[email.message.Message]:
        """
        Получение последнего письма из почтового ящика.
        Args:
            subject_filter (Optional[str]): Фильтр по теме письма.
                Если указан, выполняется поиск писем только с данной темой.
                Если None — возвращается последнее письмо без фильтрации.
            mailbox (str): Название почтового ящика.
                Например: "inbox", "sent", "spam".

        Returns:
            Optional[email.message.Message]: Объект письма, если найдено хотя бы одно письмо.
                Если писем нет — возвращается None.
        """
        with imaplib.IMAP4_SSL(self.imap_server) as mail:
            mail.login(self.email_address, self.password)
            mail.select(mailbox)

            criterion: str
            if subject_filter:
                criterion = f'(HEADER Subject "{subject_filter}")'
            else:
                criterion = "ALL"

            _, data = mail.uid("search", None, criterion)

            if not data[0]:
                return None

            latest_email_uid: bytes = data[0].split()[-1]
            _, data = mail.uid("fetch", latest_email_uid, "(RFC822)")

            raw_email: bytes = data[0][1]
            return email.message_from_bytes(raw_email)


if __name__ == "__main__":

    EMAIL_ADDRESS: str = "login@gmail.com"
    EMAIL_PASSWORD: str = "your_app_password"

    # Создаем клиента
    client: MailClient = MailClient(
        email_address=EMAIL_ADDRESS,
        password=EMAIL_PASSWORD,
    )
    
    # отправляем письма
    client.send_email(
        recipients=["vasya@email.com", "petya@email.com"],
        subject="Тема письма",
        message="Текст сообщения",
    )

    # получаем последнее письмо
    email_msg = client.get_latest_email()

    if email_msg:
        print("Тема:", email_msg["Subject"])
        print("От:", email_msg["From"])
