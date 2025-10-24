import os
import requests
import logging
import json
import csv
from bs4 import BeautifulSoup
from smtplib import SMTP_SSL
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def list_to_csv(data, file_name):
    """Saves each item in a list as a new row in a CSV file with UTF-8 encoding."""
    try:
        with open(file_name, mode='w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file)
            for item in data:
                writer.writerow([item.replace("\n", "")])
        logging.info(f"CSV file '{file_name}' has been saved successfully.")
    except Exception as e:
        logging.error(f"Error saving CSV: {e}")

def fetch_sephora_reviews(product_id="P517767", passkey=None, total_review_count=5000, limit=60):
    """Fetches reviews from Sephora and returns a deduplicated list."""
    if not passkey:
        logging.error("PassKey is required.")
        return []
    comments = set()
    offset = 0
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.5"
    }
    while offset < total_review_count:
        url = (
            f"https://api.bazaarvoice.com/data/reviews.json?"
            f"Filter=contentlocale%3Aen*&Filter=ProductId%3A{product_id}&"
            f"Sort=SubmissionTime%3Adesc&Limit={limit}&Offset={offset}&"
            f"Include=Products%2CComments&Stats=Reviews&passkey={passkey}&apiversion=5.4&Locale=en_US"
        )
        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            zed = json.loads(response.text)
            reviews = zed.get('Results', [])
            for review in reviews:
                comments.add(review.get('ReviewText', '').strip())
            offset += limit
            total_review_count = int(zed.get('TotalResults', total_review_count))
        except Exception as e:
            logging.error(f"Error fetching reviews: {e}")
            break
    comments = list(filter(None, comments))
    if comments:
        list_to_csv(comments, "KellySaveDownReviews.csv")
    else:
        logging.warning("No reviews found.")
    return comments

def send_mail(
    subject="TestSubject",
    body="This is a test email.",
    recipients=None,
    attachment_path="KellySaveDownReviews.csv"
):
    """Sends an email with optional attachment."""
    if recipients is None:
        recipients = os.environ.get("RECIPIETS", "Bsully505@yahoo.com,dwyerpkelly@gmail.com").split(",")
    sender = os.environ.get("EMAIL_USER", "bryansmessenger@gmail.com")
    password = os.environ.get("EMAIL_PASS")
    if not password:
        logging.error("Email password not set in environment variable EMAIL_PASS.")
        return
    try:
        msg = MIMEMultipart()
        msg['From'] = sender
        msg['To'] = ",".join(recipients)
        msg['Subject'] = subject
        msg.attach(MIMEText(body, "plain"))
        if os.path.exists(attachment_path):
            with open(attachment_path, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={os.path.basename(attachment_path)}",
                )
                msg.attach(part)
        else:
            logging.warning(f"Attachment '{attachment_path}' not found.")
        with SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
            server.login(sender, password)
            server.sendmail(sender, recipients, msg.as_string())
        logging.info("Email sent successfully.")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")

def main():
    passkey = os.environ.get("SEPHORA_PASSKEY", "calXm2DyQVjcCy9agq85vmTJv5ELuuBCF2sdg4BnJzJus")
    fetch_sephora_reviews(passkey=passkey)
    send_mail()

if __name__ == "__main__":
    main()


