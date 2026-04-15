import logging
from playwright.sync_api import Playwright, sync_playwright, expect
from config.config import USER_EMAIL, USER_PASSWORD, NAUKRI_URL, SMTP_CONFIG
import os
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto(NAUKRI_URL)
    logging.info('Navigate to naukri page')

    # Login to Naukri
    page.get_by_role("link", name="Login", exact=True).click()
    logging.info('Clicked login link')
    
    # Enter credentials
    email_field = page.get_by_role("textbox", name="Enter your active Email ID /")
    email_field.click()
    email_field.fill(USER_EMAIL)
    
    password_field = page.get_by_role("textbox", name="Enter your password")
    password_field.click()
    password_field.fill(USER_PASSWORD)
    
    # Submit login
    page.get_by_role("button", name="Login", exact=True).click()
    logging.info('Login completed successfully')

    # Update profile
    page.get_by_role("link", name="Complete profile").click()
    logging.info('Clicked complete profile link')
    
    page.locator("#lazyResumeHead").get_by_text("editOneTheme").click()
    logging.info('Clicked edit theme button')
    
    page.get_by_role("button", name="Save").click()
    logging.info('Clicked save button')
    
    expect(page.get_by_text("Profile updated successfully")).to_be_visible()
    logging.info('Profile updated successfully')
    
    # Cleanup
    context.close()
    browser.close()


def generate_report(status: str, timestamp: str) -> str:
    """Generate and save execution report"""
    
    report_dir = "reports"
    os.makedirs(report_dir, exist_ok=True)
    
    report_content = f"""
    Naukri Profile Update Report
    ============================
    Timestamp: {timestamp}
    Status: {status}
    Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    """
    
    report_file = os.path.join(report_dir, f"naukri_update_{timestamp}.txt")
    with open(report_file, "w") as f:
        f.write(report_content)
    
    return report_file


def send_email_notification(report_file: str, status: str) -> None:
    """Send email notification with report"""
    
    message = MIMEMultipart()
    message["From"] = SMTP_CONFIG["sender_email"]
    message["To"] = SMTP_CONFIG["sender_email"]
    message["Subject"] = f"Naukri Profile Update - {status}"
    
    body = f"Profile update {status.lower()}. See attached report."
    message.attach(MIMEText(body, "plain"))
    
    # Attach the report file
    try:
        with open(report_file, "r") as attachment:
            message.attach(MIMEText(attachment.read(), "plain", _charset="utf-8"))
    except FileNotFoundError:
        logging.warning(f"Report file {report_file} not found")
    
    try:
        with smtplib.SMTP(SMTP_CONFIG["smtp_server"], SMTP_CONFIG["smtp_port"]) as server:
            server.starttls()
            server.login(SMTP_CONFIG["sender_email"], SMTP_CONFIG["sender_password"])
            server.send_message(message)
        logging.info("Email notification sent successfully")
    except Exception as e:
        logging.error(f"Failed to send email: {str(e)}")


def run_with_reporting() -> None:
    """Run automation with reporting and notifications"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    try:
        with sync_playwright() as playwright:
            run(playwright)
        report_file = generate_report("SUCCESS", timestamp)
        send_email_notification(report_file, "SUCCESS")
        logging.info("Task completed and notification sent")
    except Exception as e:
        logging.error(f"Task failed: {str(e)}")
        report_file = generate_report("FAILED", timestamp)
        send_email_notification(report_file, "FAILED")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_with_reporting()




