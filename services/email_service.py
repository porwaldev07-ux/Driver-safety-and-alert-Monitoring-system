import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time

class EmailService:
    def __init__(self, config, contacts):
        self.config = config['email']
        self.contacts = contacts
        self.enabled = self.config.get('enabled', False)
        
        self.smtp_server = self.config.get('smtp_server', 'smtp.gmail.com')
        self.smtp_port = self.config.get('smtp_port', 587)
        self.sender_email = self.config.get('sender_email', '')
        self.password = self.config.get('sender_password', '')

    def send_sos_alert(self, location_data):
        """Send SOS email via SMTP."""
        if not self.enabled:
            print("Email service disabled in settings.")
            return False

        if "YOUR_GMAIL" in self.sender_email or "YOUR_APP_PASSWORD" in self.password:
            print("❌ SMTP Error: Default placeholder credentials detected in settings.json")
            return False

        driver_name = self.contacts['driver_info'].get('name', 'Driver')
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        
        # Determine recipients
        recipients = [c['email'] for c in self.contacts['emergency_contacts']]
        if not recipients:
            print("No emergency contacts found.")
            return False

        # Construct Email Content
        subject = f"🚨 SOS ALERT: {driver_name} needs help!"
        
        location_link = f"https://www.google.com/maps?q={location_data.get('latitude')},{location_data.get('longitude')}"
        
        body = f"""
        EMERGENCY SOS ALERT
        ------------------------------------------------
        Driver: {driver_name}
        Time: {timestamp}
        
        Status: The driver has triggered an emergency SOS signal using the Namaste gesture.
        
        📍 LOCATION DETAILS:
        Address: {location_data.get('address', 'Unknown')}
        Coordinates: {location_data.get('latitude')}, {location_data.get('longitude')}
        
        🔗 GOOGLE MAPS LINK:
        {location_link}
        
        Please contact the driver or emergency services immediately.
        ------------------------------------------------
        Sent via Driver Safety Monitor System
        """

        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = ", ".join(recipients)
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        try:
            # Connect to SMTP Server
            print(f"Connecting to SMTP {self.smtp_server}...")
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()  # Secure the connection
            server.login(self.sender_email, self.password)
            
            # Send Email
            server.sendmail(self.sender_email, recipients, msg.as_string())
            server.quit()
            
            print(f"✅ SOS Email sent successfully to {len(recipients)} contacts.")
            return True
                
        except smtplib.SMTPAuthenticationError as e:
            print(f"❌ SMTP Authentication Error: {e}")
            print("\n!!! CRITICAL EMAIL CONFIGURATION ERROR !!!")
            print("Google refused the login credentials.")
            print("POSSIBLE CAUSES:")
            print("1. 2-Step Verification is OFF. (It MUST be ON for App Passwords to work)")
            print("2. The App Password is incorrect or revoked.")
            print("3. You are trying to use your normal Gmail password (This will NOT work).")
            print("\nSOLUTION:")
            print("1. Go to Google Account > Security.")
            print("2. Enable '2-Step Verification'.")
            print("3. Search for 'App Passwords'.")
            print("4. Generate a new one and paste it into config/settings.json.")
            return False
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False
