# Configuration file with shared settings
import os
import pyaudio
# Configuration - UPDATE THESE VALUES
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',  # Change for your email provider
    'smtp_port': 587,
    'sender_email': '<youremail>@gmail.com',  # Your email
    'sender_password': 'AppPassword',  # Use app password for Gmail
    'admin_email': '<adminemail>@gmail.com',  # Admin email to receive logs
    'send_interval': 300  
}

# Local directories
LOG_DIR = "logs"
SCREENSHOT_DIR = os.path.join(LOG_DIR, "screenshots")
AUDIO_DIR = os.path.join(LOG_DIR, "audio_recordings")
KEYLOG_FILE = os.path.join(LOG_DIR, "keylog.txt")
BROWSER_ACTIVITY_FILE = os.path.join(LOG_DIR, "browser_activity.json")

# Ensure log directories exist
for directory in [LOG_DIR, SCREENSHOT_DIR, AUDIO_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

# Audio recording parameters
AUDIO_CONFIG = {
    'format': pyaudio.paInt16,
    'channels': 1,
    'rate': 44100,
    'chunk': 1024,
    'silence_threshold': 500,  # Adjust based on environment noise
    'silence_duration': 20,     # Seconds of silence before stopping recording
    'max_duration': 30         # Maximum recording duration in seconds
}