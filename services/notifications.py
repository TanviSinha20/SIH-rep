"""
Notification service for Smart Tourist Safety System
Handles SMS, email, and push notifications
"""

import asyncio
import aiohttp
import os
from typing import Dict, List, Optional
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
FIREBASE_SERVER_KEY = os.getenv("FIREBASE_SERVER_KEY")
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

class NotificationService:
    """Main notification service class"""
    
    def __init__(self):
        self.twilio_available = bool(TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN)
        self.firebase_available = bool(FIREBASE_SERVER_KEY)
        self.smtp_available = bool(SMTP_SERVER and SMTP_USERNAME and SMTP_PASSWORD)
    
    async def send_sms(self, phone_number: str, message: str) -> bool:
        """
        Send SMS notification via Twilio
        
        Args:
            phone_number: Recipient phone number
            message: SMS message content
            
        Returns:
            Boolean indicating success
        """
        if not self.twilio_available:
            print("Twilio not configured, SMS not sent")
            return False
        
        try:
            url = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Messages.json"
            
            data = {
                "From": TWILIO_PHONE_NUMBER,
                "To": phone_number,
                "Body": message
            }
            
            auth = aiohttp.BasicAuth(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=data, auth=auth) as response:
                    if response.status == 201:
                        result = await response.json()
                        print(f"SMS sent successfully: {result.get('sid')}")
                        return True
                    else:
                        error_text = await response.text()
                        print(f"SMS failed: {response.status} - {error_text}")
                        return False
        
        except Exception as e:
            print(f"SMS sending error: {str(e)}")
            return False
    
    async def send_push_notification(self, device_tokens: List[str], title: str, body: str, data: Optional[Dict] = None) -> bool:
        """
        Send push notification via Firebase
        
        Args:
            device_tokens: List of FCM device tokens
            title: Notification title
            body: Notification body
            data: Additional data payload
            
        Returns:
            Boolean indicating success
        """
        if not self.firebase_available or not device_tokens:
            print("Firebase not configured or no device tokens, push notification not sent")
            return False
        
        try:
            url = "https://fcm.googleapis.com/fcm/send"
            
            headers = {
                "Authorization": f"key={FIREBASE_SERVER_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "registration_ids": device_tokens,
                "notification": {
                    "title": title,
                    "body": body,
                    "sound": "default"
                },
                "data": data or {}
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as response:
                    if response.status == 200:
                        result = await response.json()
                        print(f"Push notification sent: {result}")
                        return True
                    else:
                        error_text = await response.text()
                        print(f"Push notification failed: {response.status} - {error_text}")
                        return False
        
        except Exception as e:
            print(f"Push notification error: {str(e)}")
            return False
    
    async def send_email(self, to_email: str, subject: str, body: str, is_html: bool = False) -> bool:
        """
        Send email notification
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body
            is_html: Whether body is HTML
            
        Returns:
            Boolean indicating success
        """
        if not self.smtp_available:
            print("SMTP not configured, email not sent")
            return False
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = SMTP_USERNAME
            msg['To'] = to_email
            msg['Subject'] = subject
            
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            text = msg.as_string()
            server.sendmail(SMTP_USERNAME, to_email, text)
            server.quit()
            
            print(f"Email sent successfully to {to_email}")
            return True
        
        except Exception as e:
            print(f"Email sending error: {str(e)}")
            return False

# Global notification service instance
notification_service = NotificationService()

# Convenience functions
async def send_emergency_sms(phone_number: str, tourist_name: str, location: str, incident_type: str) -> bool:
    """Send emergency SMS notification"""
    message = f"🚨 EMERGENCY ALERT 🚨\n\nTourist: {tourist_name}\nLocation: {location}\nIncident: {incident_type}\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nPlease respond immediately!"
    return await notification_service.send_sms(phone_number, message)

async def send_verification_notification(email: str, digital_id_hash: str) -> bool:
    """Send digital ID verification notification"""
    subject = "Digital ID Generated - Smart Tourist Safety System"
    body = f"""
    Your blockchain-based digital ID has been successfully generated!
    
    Digital ID Hash: {digital_id_hash}
    Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    
    This digital ID is valid for 1 year and can be used for verification purposes.
    
    Best regards,
    Smart Tourist Safety System
    """
    return await notification_service.send_email(email, subject, body)

async def send_geofence_alert(phone_number: str, tourist_name: str, zone_name: str, zone_type: str) -> bool:
    """Send geofence violation alert"""
    alert_level = "⚠️ WARNING" if zone_type == "unsafe" else "🚨 CRITICAL"
    message = f"{alert_level}\n\nTourist: {tourist_name}\nEntered: {zone_name}\nZone Type: {zone_type.upper()}\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    return await notification_service.send_sms(phone_number, message)

async def send_incident_update(phone_number: str, incident_id: str, status: str, notes: str = "") -> bool:
    """Send incident status update"""
    message = f"📋 INCIDENT UPDATE\n\nIncident ID: {incident_id}\nStatus: {status.upper()}\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    if notes:
        message += f"\nNotes: {notes}"
    return await notification_service.send_sms(phone_number, message)

async def send_sos_alert_to_authorities(authority_phones: List[str], tourist_name: str, location: str, emergency_contact: str) -> bool:
    """Send SOS alert to multiple authorities"""
    message = f"🚨 SOS EMERGENCY 🚨\n\nTourist: {tourist_name}\nLocation: {location}\nEmergency Contact: {emergency_contact}\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nIMMEDIATE RESPONSE REQUIRED!"
    
    results = []
    for phone in authority_phones:
        result = await notification_service.send_sms(phone, message)
        results.append(result)
    
    return any(results)  # Return True if at least one SMS was sent successfully

async def send_welcome_notification(email: str, phone: str, tourist_name: str) -> bool:
    """Send welcome notification to new tourist"""
    # Send email
    email_subject = "Welcome to Smart Tourist Safety System"
    email_body = f"""
    Dear {tourist_name},
    
    Welcome to the Smart Tourist Safety System! Your account has been successfully created.
    
    Your safety is our priority. This system provides:
    - Real-time location tracking
    - Emergency SOS button
    - Geofence alerts
    - AI-powered safety monitoring
    - Blockchain-based digital ID
    
    Please keep your phone with you and ensure location services are enabled.
    
    In case of emergency, use the SOS button in the app or call emergency services.
    
    Best regards,
    Smart Tourist Safety System Team
    """
    
    email_sent = await notification_service.send_email(email, email_subject, email_body)
    
    # Send SMS
    sms_message = f"Welcome {tourist_name}! Your Smart Tourist Safety account is ready. Stay safe! 🛡️"
    sms_sent = await notification_service.send_sms(phone, sms_message)
    
    return email_sent or sms_sent

async def send_daily_safety_tip(phone: str, tip: str) -> bool:
    """Send daily safety tip"""
    message = f"💡 Daily Safety Tip\n\n{tip}\n\nStay safe with Smart Tourist Safety System! 🛡️"
    return await notification_service.send_sms(phone, message)

# Safety tips database
SAFETY_TIPS = [
    "Always inform someone about your travel plans and expected return time.",
    "Keep copies of important documents (passport, ID) in a separate location.",
    "Stay aware of your surroundings and trust your instincts.",
    "Avoid displaying expensive items or large amounts of cash.",
    "Learn basic phrases in the local language for emergencies.",
    "Keep emergency contact numbers saved in your phone.",
    "Stay in well-lit, populated areas, especially at night.",
    "Be cautious when using public Wi-Fi networks.",
    "Keep your phone charged and carry a portable charger.",
    "Research local customs and laws before traveling."
]
