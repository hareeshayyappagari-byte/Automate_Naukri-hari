import os

# Load from environment variables or use defaults for local development
USER_EMAIL = os.getenv("USER_EMAIL", "hareesh.ayyappagari@gmail.com")

USER_PASSWORD = os.getenv("USER_PASSWORD", "harish@ktc#98")

NAUKRI_URL = os.getenv("NAUKRI_URL", "https://www.naukri.com/")

SMTP_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "sender_email": os.getenv("SENDER_EMAIL", "postbox1674l@gmail.com"),
    "sender_password": os.getenv("SENDER_PASSWORD", "umvk lyre annz jscb")
}