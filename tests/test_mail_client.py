import pytest
from mail_client import MailClient


@pytest.fixture
def client():
    return MailClient(
        email_address="test@gmail.com",
        password="password123",
    )


# Фейковый SMTP для проверки
class FakeSMTP:
    def __init__(self, *args, **kwargs):
        self.logged_in = None
        self.sent = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def ehlo(self):
        pass

    def starttls(self):
        pass

    def login(self, email, password):
        self.logged_in = (email, password)

    def sendmail(self, from_addr, to_addrs, msg):
        self.sent = (from_addr, to_addrs, msg)


def test_send_email(monkeypatch, client):
    fake_smtp = FakeSMTP()
    monkeypatch.setattr("smtplib.SMTP", lambda *args, **kwargs: fake_smtp)

    client.send_email(
        recipients=["user1@mail.com", "user2@mail.com"],
        subject="Test Subject",
        message="Test Message",
    )

    assert fake_smtp.logged_in == ("test@gmail.com", "password123")

    assert fake_smtp.sent[0] == "test@gmail.com"
    assert fake_smtp.sent[1] == [
        "user1@mail.com",
        "user2@mail.com",
    ]


# Фейковый IMAP с пустым ящиком для проверки
class FakeIMAPEmpty:
    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def login(self, *args):
        pass

    def select(self, mailbox):
        pass

    def uid(self, *args):
        return ("OK", [b""])


# Проверка на неполучение письма
def test_get_latest_email_none(monkeypatch, client):
    monkeypatch.setattr(
        "imaplib.IMAP4_SSL",
        lambda *args, **kwargs: FakeIMAPEmpty(),
    )

    assert client.get_latest_email() is None


# Фейковый IMAP с письмами для проверки
class FakeIMAPWithEmail:
    def __init__(self, *args, **kwargs):
        self.call_count = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def login(self, *args, **kwargs):
        pass

    def select(self, mailbox):
        pass

    def uid(self, command, *args):
        self.call_count += 1

        if self.call_count == 1:
            return ("OK", [b"123"])
        if self.call_count == 2:
            return ("OK", [(b"RFC822", b"raw_email")])

        return ("OK", [b""])


# Тест на получение письма
def test_get_latest_email_success(monkeypatch, client):
    monkeypatch.setattr(
        "imaplib.IMAP4_SSL",
        lambda *args, **kwargs: FakeIMAPWithEmail(),
    )

    fake_email_obj = object()
    monkeypatch.setattr(
        "email.message_from_bytes",
        lambda x: fake_email_obj,
    )

    result = client.get_latest_email()

    assert result is fake_email_obj