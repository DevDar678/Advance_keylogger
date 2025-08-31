import os
import zipfile
import smtplib
import ssl
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from config import LOG_DIR
import time
# Email Logger
class EmailLogger:
    def __init__(self, config):
        self.config = config
        self.last_sent_time = 0
        
    def create_zip_archive(self):
        """Create a zip file containing all logs"""
        zip_path = os.path.join(LOG_DIR, "logs_archive.zip")
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Add all log files
                for root, _, files in os.walk(LOG_DIR):
                    for file in files:
                        if file.endswith(('.txt', '.json', '.png', '.wav')):
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, LOG_DIR)
                            zipf.write(file_path, arcname)
            
            return zip_path
        except Exception as e:
            print(f"Error creating zip archive: {e}")
            return None
    
    def send_email_with_logs(self):
        """Send email with attached logs"""
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = self.config['sender_email']
            msg['To'] = self.config['admin_email']
            msg['Subject'] = f"Monitoring Logs - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            # Email body
            body = f"""
            Monitoring System Report
            Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            This email contains captured logs, screenshots, and audio recordings.
            Log files are attached in the zip archive.
            """
            msg.attach(MIMEText(body, 'plain'))
            
            # Create and attach zip file
            zip_path = self.create_zip_archive()
            if zip_path and os.path.exists(zip_path):
                with open(zip_path, 'rb') as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(zip_path))
                part['Content-Disposition'] = f'attachment; filename="{os.path.basename(zip_path)}"'
                msg.attach(part)
            
            # Connect to SMTP server and send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                server.starttls(context=context)
                server.login(self.config['sender_email'], self.config['sender_password'])
                server.send_message(msg)
            
            print(f"Logs sent successfully to {self.config['admin_email']}")
            
            # Clean up zip file
            if zip_path and os.path.exists(zip_path):
                os.remove(zip_path)
                
            return True
            
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def check_and_send_logs(self):
        """Check if it's time to send logs and send them"""
        current_time = time.time()
        if current_time - self.last_sent_time >= self.config['send_interval']:
            if self.send_email_with_logs():
                self.last_sent_time = current_time