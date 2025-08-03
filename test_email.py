import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import socket

def test_smtp_connection(host, port):
    """Test if SMTP server is reachable"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception as e:
        print(f"Connection test failed: {e}")
        return False

def send_email_with_report():
    # SMTP server configuration - Try multiple port options
    smtp_options = [
            ("127.0.0.1", 2525),  # Alternative port
        ("localhost", 2525),  # Alternative port
        ("127.0.0.1", 25),    # Standard port
        ("localhost", 25),    # Standard port
    ]
    
    smtp_server = None
    smtp_port = None
    
    # Test which SMTP server is reachable
    for server, port in smtp_options:
        print(f"Testing connection to {server}:{port}...")
        if test_smtp_connection(server, port):
            smtp_server = server
            smtp_port = port
            print(f"Successfully connected to {server}:{port}")
            break
        else:
            print(f"Failed to connect to {server}:{port}")
    
    if not smtp_server:
        print("No SMTP server is reachable. Please check:")
        print("1. Run: docker ps | grep smtp")
        print("2. Run: docker logs stockwise-smtp")
        print("3. Run: netstat -tlnp | grep :25")
        print("4. Try running: docker start stockwise-smtp")
        return False
    
    # Email configuration
    sender_email = "stockwise@tianshen.store"
    recipient_email = "johnx35753@gmail.com"
    subject = "StockWise Daily Report"
    
    # Read the text file
    try:
        with open("logs/report.txt", "r", encoding="utf-8") as file:
            report_content = file.read()
    except FileNotFoundError:
        print("Error: logs/report.txt file not found!")
        return False
    except Exception as e:
        print(f"Error reading file: {e}")
        return False
    
    # Create message
    message = MIMEMultipart('alternative')
    message["From"] = f"StockWise <{sender_email}>"
    message["To"] = recipient_email
    message["Subject"] = subject
    
    # Create both plain text and HTML versions
    text_body = report_content
    
    html_body = f"""
    <html>
    <body>
        <h2>StockWise Daily Report</h2>
        <pre style="font-family: monospace; white-space: pre-wrap;">{report_content}</pre>
        <br>
        <p>Best regards,<br>Your StockWise Team</p>
    </body>
    </html>
    """
    
    # Attach both versions
    message.attach(MIMEText(text_body, "plain"))
    message.attach(MIMEText(html_body, "html"))
    
    try:
        print(f"Connecting to SMTP server {smtp_server}:{smtp_port}...")
        # Create SMTP session
        server = smtplib.SMTP(smtp_server, smtp_port)
        
        print("Sending email...")
        # Send email
        server.send_message(message)
        server.quit()
        
        print("Email sent successfully!")
        return True
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

if __name__ == "__main__":
    send_email_with_report()
