import email
from flask import Flask, flash, redirect, render_template, request, jsonify, url_for
import logging
import smtplib
from email.message import EmailMessage

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'  # keep secret in production

# --- Explicit mail configuration (no environment variables) ---
MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 587
MAIL_USE_TLS = True

# Gmail App details
MAIL_USERNAME = 'alfredprosperselvalie@gmail.com'         # your Gmail address
MAIL_PASSWORD = 'jrnf mtvz pwzq awsf'            # Gmail app password (recommended)
MAIL_DEFAULT_SENDER = 'alfredprosperselvalie@gmail.com'   # sender shown in email
RECIPIENT = 'alfredprosperselvalie@gmail.com'            # where form emails should be delivered
# -------------------------------------------------------------

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

#Default home page rendered here.
@app.route('/')
def home():
    # <select name="subject"> and inputs named fname, email, message
    return render_template('index.html')

#This is the contact form endpoint.
@app.route("/contact", methods=["POST"])
def contact():
    try:
        # get form fields
        fname = request.form.get("fname", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "Other").strip()
        message_body = request.form.get("message", "").strip()

        # basic validation
        missing = []
        if not fname:
            missing.append("fname")
        if not email:
            missing.append("email")
        if not message_body:
            missing.append("message")
        if missing:
            logger.warning("Missing fields: %s", missing)
            return jsonify({"success": False, "error": "Missing required fields", "missing": missing}), 400

        # build email message
        msg = EmailMessage()
        msg["From"] = MAIL_DEFAULT_SENDER
        msg["To"] = RECIPIENT
        msg["Subject"] = f"Contact form: {subject} — {fname}"
        body = (
            f"New contact form submission\n\n"
            f"Name: {fname}\n"
            f"Email: {email}\n"
            f"Service: {subject}\n\n"
            f"Message:\n{message_body}\n"
        )
        msg.set_content(body)

        # send email with SMTP and explicit error handling
        try:
            with smtplib.SMTP(MAIL_SERVER, MAIL_PORT, timeout=15) as smtp:
                smtp.ehlo()
                if MAIL_USE_TLS:
                    smtp.starttls()
                    smtp.ehlo()
                try:
                    smtp.login(MAIL_USERNAME, MAIL_PASSWORD)
                except smtplib.SMTPAuthenticationError:
                    logger.exception("SMTP authentication failed.")
                    return jsonify({"success": False, "error": "SMTP authentication failed"}), 502
                except smtplib.SMTPException:
                    logger.exception("SMTP login error.")
                    return jsonify({"success": False, "error": "SMTP login error"}), 502

                try:
                    smtp.send_message(msg)
                except smtplib.SMTPRecipientsRefused:
                    logger.exception("Recipient refused.")
                    return jsonify({"success": False, "error": "Recipient refused by SMTP server"}), 502
                except smtplib.SMTPException:
                    logger.exception("Failed to send email.")
                    return url_for("index"), 502

        except (smtplib.SMTPConnectError, smtplib.SMTPServerDisconnected):
            logger.exception("SMTP connection error.")
            return jsonify({"success": False, "error": "Unable to connect to SMTP server"}), 502
        except Exception:
            logger.exception("Unexpected SMTP error.")
            return jsonify({"success": False, "error": "Unexpected SMTP error"}), 502

        logger.info("Contact email sent successfully from %s", email)
        flash("Your message was sent successfully!", "success")  # <-- flash success message
        return redirect(url_for('home'))                        # <-- redirect to form page
    except Exception:
        logger.exception("Unhandled error in contact endpoint.")
        return jsonify({"success": False, "error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(debug=True)
