import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import Optional, List, Dict, Any
import logging
from jinja2 import Template
import os
from pathlib import Path

from app.core.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    """Email service for sending various types of emails"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.email_from = settings.EMAIL_FROM or settings.SMTP_USER
        
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """Send email with optional HTML content and attachments"""
        if not all([self.smtp_host, self.smtp_port, self.smtp_user, self.smtp_password]):
            logger.warning(f"Email not configured. Would send to {to_email}: {subject}")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_from
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add text body
            if body:
                msg.attach(MIMEText(body, 'plain'))
            
            # Add HTML body
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    self._add_attachment(msg, attachment)
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
    
    def _add_attachment(self, msg: MIMEMultipart, attachment: Dict[str, Any]):
        """Add attachment to email message"""
        try:
            if 'file_path' in attachment:
                # Attachment from file
                with open(attachment['file_path'], 'rb') as f:
                    part = MIMEApplication(f.read(), Name=attachment.get('filename', 'attachment'))
            elif 'content' in attachment:
                # Attachment from content
                part = MIMEApplication(attachment['content'], Name=attachment.get('filename', 'attachment'))
            else:
                return
            
            part['Content-Disposition'] = f'attachment; filename="{attachment.get("filename", "attachment")}"'
            msg.attach(part)
            
        except Exception as e:
            logger.error(f"Failed to add attachment: {e}")
    
    async def send_template_email(
        self,
        to_email: str,
        subject: str,
        template_name: str,
        template_data: Dict[str, Any],
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> bool:
        """Send email using Jinja2 template"""
        try:
            # Load template
            template_path = Path(__file__).parent.parent / "templates" / "email" / f"{template_name}.html"
            if not template_path.exists():
                logger.error(f"Email template not found: {template_name}")
                return False
            
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            
            # Render template
            template = Template(template_content)
            html_body = template.render(**template_data)
            
            # Extract text version from HTML (simplified)
            text_body = self._html_to_text(html_body)
            
            # Send email
            return await self.send_email(
                to_email=to_email,
                subject=subject,
                body=text_body,
                html_body=html_body,
                attachments=attachments
            )
            
        except Exception as e:
            logger.error(f"Failed to send template email to {to_email}: {e}")
            return False
    
    def _html_to_text(self, html: str) -> str:
        """Convert HTML to plain text (simplified version)"""
        import re
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', html)
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        # Trim whitespace
        text = text.strip()
        return text

# Global email service instance
email_service = EmailService()

# Email template functions
async def send_welcome_email(email: str, username: str):
    """Send welcome email to new user"""
    subject = "🎉 مرحباً بك في TechVerse - النظام البيئي التقني الموحد!"
    
    template_data = {
        "username": username,
        "welcome_message": "نرحب بك في منصة TechVerse - حيث يلتقي التعليم، التجارة، والمجتمع في نظام بيئي واحد!",
        "features": [
            "التعلم التفاعلي مع الذكاء الاصطناعي",
            "سوق المكونات القابلة لإعادة الاستخدام",
            "مجتمع احترافي متكامل",
            "نظام دفع آمن بالعملات الرقمية",
            "تواصل آمن ومشفر"
        ],
        "action_url": f"{settings.FRONTEND_URL}/dashboard",
        "action_text": "ابدأ رحلتك الآن"
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="welcome",
        template_data=template_data
    )

async def send_verification_email(email: str, username: str):
    """Send email verification email"""
    token = generate_email_verification_token(email)
    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    
    subject = "🔐 تحقق من بريدك الإلكتروني في TechVerse"
    
    template_data = {
        "username": username,
        "verification_url": verification_url,
        "expiration_hours": 48
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="verify_email",
        template_data=template_data
    )

async def send_password_reset_email(email: str, username: str):
    """Send password reset email"""
    token = generate_password_reset_token(email)
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    
    subject = "🔒 إعادة تعيين كلمة المرور في TechVerse"
    
    template_data = {
        "username": username,
        "reset_url": reset_url,
        "expiration_hours": 24
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="password_reset",
        template_data=template_data
    )

async def send_2fa_setup_email(email: str, username: str):
    """Send 2FA setup email"""
    subject = "🔐 إعداد المصادقة الثنائية في TechVerse"
    
    template_data = {
        "username": username,
        "setup_url": f"{settings.FRONTEND_URL}/security/2fa"
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="2fa_setup",
        template_data=template_data
    )

async def send_security_alert_email(email: str, username: str, alert_type: str, details: Dict[str, Any]):
    """Send security alert email"""
    subject = f"⚠️ تنبيه أمني: {alert_type}"
    
    template_data = {
        "username": username,
        "alert_type": alert_type,
        "alert_details": details,
        "action_url": f"{settings.FRONTEND_URL}/security",
        "contact_support_url": f"{settings.FRONTEND_URL}/support"
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="security_alert",
        template_data=template_data
    )

async def send_marketplace_notification_email(email: str, username: str, notification_type: str, item_data: Dict[str, Any]):
    """Send marketplace notification email"""
    subject = f"📦 إشعار من سوق TechVerse: {notification_type}"
    
    template_data = {
        "username": username,
        "notification_type": notification_type,
        "item_data": item_data,
        "marketplace_url": f"{settings.FRONTEND_URL}/marketplace"
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="marketplace_notification",
        template_data=template_data
    )

async def send_course_completion_email(email: str, username: str, course_data: Dict[str, Any]):
    """Send course completion email"""
    subject = f"🎓 مبروك! لقد أكملت دورة: {course_data['title']}"
    
    template_data = {
        "username": username,
        "course_data": course_data,
        "certificate_url": course_data.get('certificate_url', ''),
        "continue_learning_url": f"{settings.FRONTEND_URL}/learning"
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="course_completion",
        template_data=template_data
    )

async def send_techcoin_transaction_email(email: str, username: str, transaction_data: Dict[str, Any]):
    """Send TechCoin transaction email"""
    subject = f"💸 معاملة TechCoin: {transaction_data['type']}"
    
    template_data = {
        "username": username,
        "transaction_data": transaction_data,
        "wallet_url": f"{settings.FRONTEND_URL}/wallet"
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="techcoin_transaction",
        template_data=template_data
    )

async def send_bug_bounty_reward_email(email: str, username: str, bounty_data: Dict[str, Any]):
    """Send bug bounty reward email"""
    subject = f"🐛 مكافأة اكتشاف ثغرة: {bounty_data['amount']} TechCoin"
    
    template_data = {
        "username": username,
        "bounty_data": bounty_data,
        "bug_bounty_url": f"{settings.FRONTEND_URL}/bug-bounty"
    }
    
    return await email_service.send_template_email(
        to_email=email,
        subject=subject,
        template_name="bug_bounty_reward",
        template_data=template_data
    )

async def send_admin_alert_email(alert_type: str, alert_data: Dict[str, Any]):
    """Send admin alert email"""
    if not settings.ADMIN_EMAIL:
        return False
    
    subject = f"🚨 تنبيه للمشرف: {alert_type}"
    
    template_data = {
        "alert_type": alert_type,
        "alert_data": alert_data,
        "admin_url": f"{settings.FRONTEND_URL}/admin"
    }
    
    return await email_service.send_template_email(
        to_email=settings.ADMIN_EMAIL,
        subject=subject,
        template_name="admin_alert",
        template_data=template_data
    )

# Helper functions for token generation (these would be imported from security module)
def generate_email_verification_token(email: str) -> str:
    """Generate email verification token"""
    from app.utils.security import create_access_token
    from datetime import timedelta
    return create_access_token(
        {"sub": email, "type": "email_verification"},
        timedelta(hours=48)
    )

def generate_password_reset_token(email: str) -> str:
    """Generate password reset token"""
    from app.utils.security import create_access_token
    from datetime import timedelta
    return create_access_token(
        {"sub": email, "type": "password_reset"},
        timedelta(hours=24)
    )

# Utility function to check email service status
async def check_email_service_status() -> Dict[str, Any]:
    """Check email service status and configuration"""
    try:
        # Test SMTP connection
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.noop()
        
        return {
            "status": "healthy",
            "configured": True,
            "smtp_host": settings.SMTP_HOST,
            "smtp_port": settings.SMTP_PORT,
            "smtp_user": settings.SMTP_USER
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "configured": bool(settings.SMTP_HOST and settings.SMTP_USER),
            "error": str(e)
        }