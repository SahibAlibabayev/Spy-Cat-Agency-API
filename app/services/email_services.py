import smtplib
from email.mime.text import MIMEText
from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.core.config import settings

env = Environment(
    loader=FileSystemLoader("app/emails/templates"),
    autoescape=select_autoescape(["html","xml"])
)

def send_html_email(to_email:str, subject: str, template_name: str, context: dict):
    template = env.get_template(template_name)
    html_content = template.render(**context)
    msg = MIMEText(html_content, "html")
    msg["Subject"] = subject
    msg["From"] = str(settings.SMTP_FROM)
    msg["TO"] = to_email

    if settings.SMTP_TLS:
        server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
        server.starttls()
    else:
        server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)

    if settings.SMTP_USER and settings.SMTP_PASSWORD:
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)

    server.sendmail(str(settings.SMTP_FROM),[to_email], msg.as_string())
    server.quit()
















