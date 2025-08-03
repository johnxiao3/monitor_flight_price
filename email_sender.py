#!/usr/bin/env python3
"""
Email Sender Module
Handles all email functionality for the flight price monitor.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import logging
from dataclasses import dataclass
from typing import Optional, List
import os

@dataclass
class EmailConfig:
    """Email configuration"""
    smtp_server: str
    smtp_port: int
    smtp_user: str
    smtp_password: str
    to_email: str
    enabled: bool = True

class EmailSender:
    def __init__(self, config: EmailConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)

    def send_email(self, subject: str, body: str, attachments: Optional[List[str]] = None) -> bool:
        """
        Send email with optional attachments
        
        Args:
            subject: Email subject line
            body: Email body text
            attachments: List of file paths to attach (optional)
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        if not self.config.enabled:
            self.logger.info("Email sending is disabled in configuration")
            return True  # Return True to not break the flow
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.config.smtp_user
            msg['To'] = self.config.to_email
            msg['Subject'] = subject
            
            # Add body
            msg.attach(MIMEText(body, 'plain'))
            
            # Add attachments if provided
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        self._attach_file(msg, file_path)
                    else:
                        self.logger.warning(f"Attachment file not found: {file_path}")
            
            # Send email
            with smtplib.SMTP(self.config.smtp_server, self.config.smtp_port) as server:
                server.starttls()
                server.login(self.config.smtp_user, self.config.smtp_password)
                
                text = msg.as_string()
                server.sendmail(self.config.smtp_user, self.config.to_email, text)
            
            self.logger.info(f"Email sent successfully to {self.config.to_email}")
            self.logger.debug(f"Email subject: {subject}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            self.logger.error(f"SMTP authentication failed: {e}")
            self.logger.error("Check your email credentials and app password")
            return False
            
        except smtplib.SMTPRecipientsRefused as e:
            self.logger.error(f"Recipient email refused: {e}")
            self.logger.error("Check the recipient email address")
            return False
            
        except smtplib.SMTPServerDisconnected as e:
            self.logger.error(f"SMTP server disconnected: {e}")
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False

    def _attach_file(self, msg: MIMEMultipart, file_path: str):
        """Attach a file to the email message"""
        try:
            with open(file_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            
            filename = os.path.basename(file_path)
            part.add_header(
                    'Content-Disposition',
                f'attachment; filename= {filename}',
            )
            
            msg.attach(part)
            self.logger.debug(f"Attached file: {filename}")
            
        except Exception as e:
            self.logger.error(f"Failed to attach file {file_path}: {e}")

    def send_html_email(self, subject: str, html_body: str, text_body: Optional[str] = None) -> bool:
        """
        Send HTML email with optional plain text fallback
        
        Args:
            subject: Email subject line
            html_body: HTML formatted email body
            text_body: Plain text fallback (optional)
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        if not self.config.enabled:
            self.logger.info("Email sending is disabled in configuration")
            return True
        
        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = self.config.smtp_user
            msg['To'] = self.config.to_email
            msg['Subject'] = subject
            
            # Add plain text version if provided
            if text_body:
                part1 = MIMEText(text_body, 'plain')
                msg.attach(part1)
            
            # Add HTML version
            part2 = MIMEText(html_body, 'html')
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.config.smtp_server, self.config.smtp_port) as server:
                server.starttls()
                server.login(self.config.smtp_user, self.config.smtp_password)
                
                text = msg.as_string()
                server.sendmail(self.config.smtp_user, self.config.to_email, text)
            
            self.logger.info(f"HTML email sent successfully to {self.config.to_email}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send HTML email: {e}")
            return False

    def test_connection(self) -> bool:
        """
        Test email connection and authentication
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        if not self.config.enabled:
            self.logger.info("Email is disabled - skipping connection test")
            return True
        
        try:
            with smtplib.SMTP(self.config.smtp_server, self.config.smtp_port) as server:
                server.starttls()
                server.login(self.config.smtp_user, self.config.smtp_password)
            
            self.logger.info("Email connection test successful")
            return True
            
        except smtplib.SMTPAuthenticationError:
            self.logger.error("Email authentication failed - check credentials")
            return False
            
        except Exception as e:
            self.logger.error(f"Email connection test failed: {e}")
            return False

    def send_test_email(self) -> bool:
        """Send a test email to verify configuration"""
        if not self.config.enabled:
            self.logger.info("Email is disabled - skipping test email")
            return True
        
        subject = "Flight Price Monitor - Test Email"
        body = """
This is a test email from your Flight Price Monitor.

If you receive this email, your email configuration is working correctly!

Configuration Details:
- SMTP Server: {smtp_server}:{smtp_port}
- From: {from_email}
- To: {to_email}

You can now run the flight price monitor with confidence.
        """.format(
                smtp_server=self.config.smtp_server,
            smtp_port=self.config.smtp_port,
            from_email=self.config.smtp_user,
            to_email=self.config.to_email
        )
        
        return self.send_email(subject, body)

def create_email_sender_from_dict(email_config: dict) -> EmailSender:
    """Create EmailSender from dictionary configuration"""
    config = EmailConfig(**email_config)
    return EmailSender(config)

# Example usage and testing
if __name__ == "__main__":
    # Configure logging for standalone testing
    logging.basicConfig(
            level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Example configuration for testing
    test_config = EmailConfig(
            smtp_server="smtp.gmail.com",
        smtp_port=587,
        smtp_user="your_email@gmail.com",
        smtp_password="your_app_password",
        to_email="recipient@gmail.com",
        enabled=True  # Set to False to disable email
    )
    
    sender = EmailSender(test_config)
    
    # Test connection
    if sender.test_connection():
        print("✅ Email connection successful")
        
        # Send test email
        if sender.send_test_email():
            print("✅ Test email sent successfully")
        else:
            print("❌ Failed to send test email")
    else:
        print("❌ Email connection failed")
