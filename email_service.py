"""
Email Service Module for sending reports and notifications
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import socket
import os
from typing import List, Optional, Tuple
from pathlib import Path


class EmailService:
    """Modular email service for sending reports and notifications"""
    
    def __init__(self, sender_email: str = "flightticketmonitor@tianshen.store", 
                 sender_name: str = "Flight Ticket Monitor"):
        """
        Initialize the email service
        
        Args:
            sender_email: Email address to send from
            sender_name: Display name for the sender
        """
        self.sender_email = sender_email
        self.sender_name = sender_name
        self.smtp_server = None
        self.smtp_port = None
        
        # Discover available SMTP server
        self._discover_smtp_server()
    
    def _test_smtp_connection(self, host: str, port: int) -> bool:
        """Test if SMTP server is reachable"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except Exception:
            return False
    
    def _discover_smtp_server(self) -> None:
        """Discover and set the available SMTP server"""
        smtp_options = [
                ("127.0.0.1", 25),
            ("localhost", 25),
            ("127.0.0.1", 2525),
            ("localhost", 2525),
        ]
        
        for server, port in smtp_options:
            if self._test_smtp_connection(server, port):
                self.smtp_server = server
                self.smtp_port = port
                break
    
    def is_available(self) -> bool:
        """Check if email service is available"""
        return self.smtp_server is not None and self.smtp_port is not None
    
    def send_text_file(self, 
                      file_path: str, 
                      recipient_email: str, 
                      subject: str = "Flight ticket search result",
                      additional_message: str = "") -> bool:
        """
        Send a text file as email content
        
        Args:
            file_path: Path to the text file to send
            recipient_email: Recipient's email address
            subject: Email subject line
            additional_message: Additional message to include before the file content
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        if not self.is_available():
            print("Error: No SMTP server available")
            return False
        
        # Read the file
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                print(f"Error: File {file_path} not found!")
                return False
                
            with open(file_path, "r", encoding="utf-8") as file:
                file_content = file.read()
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
        
        # Prepare email content
        if additional_message:
            text_body = f"{additional_message}\n\n{file_content}"
        else:
            text_body = file_content
        
        return self._send_email(recipient_email, subject, text_body, file_content)
    
    def send_report(self, 
                   report_content: str, 
                   recipient_email: str, 
                   subject: str = "Flight ticket search result",
                   additional_message: str = "") -> bool:
        """
        Send report content directly as email
        
        Args:
            report_content: The report content to send
            recipient_email: Recipient's email address
            subject: Email subject line
            additional_message: Additional message to include before the report
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        if not self.is_available():
            print("Error: No SMTP server available")
            return False
        
        # Prepare email content
        if additional_message:
            text_body = f"{additional_message}\n\n{report_content}"
        else:
            text_body = report_content
        
        return self._send_email(recipient_email, subject, text_body, report_content)
    
    def send_to_multiple(self, 
                        file_path: str, 
                        recipient_emails: List[str], 
                        subject: str = "Flight ticket search result",
                        additional_message: str = "") -> dict:
        """
        Send email to multiple recipients
        
        Args:
            file_path: Path to the text file to send
            recipient_emails: List of recipient email addresses
            subject: Email subject line
            additional_message: Additional message to include
            
        Returns:
            dict: Results for each recipient {email: success_status}
        """
        results = {}
        for email in recipient_emails:
            results[email] = self.send_text_file(file_path, email, subject, additional_message)
        return results
    
    def _send_email(self, recipient_email: str, subject: str, text_body: str, report_content: str) -> bool:
        """Internal method to send the actual email"""
        try:
            # Create message
            message = MIMEMultipart('alternative')
            message["From"] = f"{self.sender_name} <{self.sender_email}>"
            message["To"] = recipient_email
            message["Subject"] = subject
            
            # Create HTML version
            html_body = f"""
            <html>
            <body>
                <h2>{subject}</h2>
                <pre style="font-family: monospace; white-space: pre-wrap; background-color: #f5f5f5; padding: 15px; border-radius: 5px;">{report_content}</pre>
                <br>
                <p>Best regards,<br>Your Flight Ticket Monitor Team</p>
            </body>
            </html>
            """
            
            # Attach both versions
            message.attach(MIMEText(text_body, "plain"))
            message.attach(MIMEText(html_body, "html"))
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.send_message(message)
            server.quit()
            
            print(f"Email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"Error sending email to {recipient_email}: {e}")
            return False


# Convenience functions for easy usage
def send_report_file(file_path: str, 
                    recipient_email: str, 
                    subject: str = "Flight ticket search result",
                    additional_message: str = "") -> bool:
    """
    Convenience function to send a report file
    
    Args:
        file_path: Path to the report file
        recipient_email: Recipient's email address
        subject: Email subject line
        additional_message: Additional message to include
        
    Returns:
        bool: True if sent successfully
    """
    email_service = EmailService()
    return email_service.send_text_file(file_path, recipient_email, subject, additional_message)


def send_report_content(report_content: str, 
                       recipient_email: str, 
                       subject: str = "Flight ticket search result",
                       additional_message: str = "") -> bool:
    """
    Convenience function to send report content directly
    
    Args:
        report_content: The report content to send
        recipient_email: Recipient's email address
        subject: Email subject line
        additional_message: Additional message to include
        
    Returns:
        bool: True if sent successfully
    """
    email_service = EmailService()
    return email_service.send_report(report_content, recipient_email, subject, additional_message)


# Example usage
if __name__ == "__main__":
    # Example 1: Send a file
    success = send_report_file(
            file_path="logs/report.txt",
        recipient_email="johnx35753@gmail.com",
        subject="Flight ticket search result",
        additional_message="Here's your latest flight search results:"
    )
    
    if success:
        print("Report sent successfully!")
    else:
        print("Failed to send report")
    
    # Example 2: Using the class directly for multiple operations
    email_service = EmailService()
    
    if email_service.is_available():
        # Send to single recipient
        email_service.send_text_file(
                "logs/report.txt", 
            "johnx35753@gmail.com"
        )
        
        # Send to multiple recipients
        recipients = ["johnx35753@gmail.com", "another@example.com"]
        results = email_service.send_to_multiple("logs/report.txt", recipients)
        print("Multiple send results:", results)
    else:
        print("Email service not available")
