"""Email service for sending transactional emails.

Supports SMTP for production and console logging for development.
Configuration via environment variables.
"""

import logging
import os
import secrets
from dataclasses import dataclass
from datetime import datetime, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from smtplib import SMTP, SMTP_SSL
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class EmailConfig:
    """Email service configuration."""
    
    # SMTP settings
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    use_tls: bool = True
    use_ssl: bool = False
    
    # Sender settings
    from_email: str = "noreply@cyberronin.app"
    from_name: str = "Cyberronin"
    
    # Development mode
    dev_mode: bool = False  # Logs to console instead of sending
    dev_mode_capture: bool = False  # Captures last email for testing
    
    @classmethod
    def from_env(cls) -> "EmailConfig":
        """Load configuration from environment variables."""
        dev_mode = os.getenv("EMAIL_DEV_MODE", "false").lower() == "true"
        
        return cls(
            smtp_host=os.getenv("SMTP_HOST", ""),
            smtp_port=int(os.getenv("SMTP_PORT", "587")),
            smtp_username=os.getenv("SMTP_USERNAME"),
            smtp_password=os.getenv("SMTP_PASSWORD"),
            use_tls=os.getenv("SMTP_USE_TLS", "true").lower() == "true",
            use_ssl=os.getenv("SMTP_USE_SSL", "false").lower() == "true",
            from_email=os.getenv("FROM_EMAIL", "noreply@cyberronin.app"),
            from_name=os.getenv("FROM_NAME", "Cyberronin"),
            dev_mode=dev_mode,
            dev_mode_capture=os.getenv("EMAIL_DEV_CAPTURE", "false").lower() == "true",
        )
    
    def is_configured(self) -> bool:
        """Check if email is properly configured."""
        if self.dev_mode:
            return True
        return bool(self.smtp_host and self.smtp_username and self.smtp_password)


# Global instance for capturing emails in tests
_last_sent_email: Optional[dict] = None


def get_last_sent_email() -> Optional[dict]:
    """Get the last email sent (for testing purposes)."""
    return _last_sent_email


def clear_last_sent_email():
    """Clear the captured last email."""
    global _last_sent_email
    _last_sent_email = None


class EmailService:
    """Service for sending transactional emails."""
    
    def __init__(self, config: Optional[EmailConfig] = None):
        self.config = config or EmailConfig.from_env()
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
    ) -> bool:
        """Send an email.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML version of the email
            text_content: Plain text version (optional)
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not text_content:
            # Simple HTML to text conversion
            text_content = html_content.replace("<br>", "\n").replace("<br/>", "\n")
            # Strip HTML tags (basic)
            import re
            text_content = re.sub(r'<[^>]+>', '', text_content)
        
        # Capture for testing if enabled
        if self.config.dev_mode_capture:
            global _last_sent_email
            _last_sent_email = {
                "to": to_email,
                "subject": subject,
                "html": html_content,
                "text": text_content,
                "sent_at": datetime.now(timezone.utc).isoformat(),
            }
        
        if self.config.dev_mode:
            # Development mode: log to console
            logger.info("=" * 60)
            logger.info("EMAIL WOULD BE SENT (Dev Mode)")
            logger.info("=" * 60)
            logger.info(f"To: {to_email}")
            logger.info(f"From: {self.config.from_name} <{self.config.from_email}>")
            logger.info(f"Subject: {subject}")
            logger.info("-" * 60)
            logger.info(text_content)
            logger.info("=" * 60)
            return True
        
        if not self.config.is_configured():
            logger.error("Email service not configured. Check SMTP settings.")
            return False
        
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{self.config.from_name} <{self.config.from_email}>"
            msg["To"] = to_email
            
            # Attach parts
            msg.attach(MIMEText(text_content, "plain"))
            msg.attach(MIMEText(html_content, "html"))
            
            # Send via SMTP
            if self.config.use_ssl:
                server = SMTP_SSL(self.config.smtp_host, self.config.smtp_port)
            else:
                server = SMTP(self.config.smtp_host, self.config.smtp_port)
                
            if self.config.use_tls and not self.config.use_ssl:
                server.starttls()
            
            if self.config.smtp_username and self.config.smtp_password:
                server.login(self.config.smtp_username, self.config.smtp_password)
            
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def send_verification_email(
        self,
        to_email: str,
        verification_token: str,
        base_url: str = "http://localhost:8080",
    ) -> bool:
        """Send email verification email.
        
        Args:
            to_email: User's email address
            verification_token: The verification token
            base_url: Base URL for the verification link
            
        Returns:
            True if sent successfully
        """
        verification_url = f"{base_url}/ui/verify-email?token={verification_token}"
        
        subject = "Verify your email - Cyberronin"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Verify your email</title>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    background-color: #f5f5f5;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 12px;
                    padding: 40px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                .logo {{
                    text-align: center;
                    margin-bottom: 30px;
                }}
                h1 {{
                    color: #111827;
                    font-size: 24px;
                    font-weight: 600;
                    margin-bottom: 16px;
                }}
                p {{
                    color: #4b5563;
                    font-size: 16px;
                    line-height: 1.6;
                    margin-bottom: 24px;
                }}
                .button {{
                    display: inline-block;
                    background: #2563eb;
                    color: white;
                    text-decoration: none;
                    padding: 14px 28px;
                    border-radius: 8px;
                    font-weight: 500;
                    font-size: 16px;
                }}
                .button:hover {{
                    background: #1d4ed8;
                }}
                .link-fallback {{
                    margin-top: 24px;
                    padding: 16px;
                    background: #f3f4f6;
                    border-radius: 8px;
                    word-break: break-all;
                }}
                .link-fallback a {{
                    color: #2563eb;
                    font-size: 14px;
                }}
                .footer {{
                    margin-top: 40px;
                    padding-top: 24px;
                    border-top: 1px solid #e5e7eb;
                    color: #9ca3af;
                    font-size: 14px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="logo">
                    <svg width="48" height="48" viewBox="0 0 22 22" fill="none">
                        <rect width="22" height="22" rx="5" fill="#2563eb"/>
                        <path d="M6 16 L11 6 L16 16" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                        <path d="M8 13h6" stroke="white" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                </div>
                
                <h1>Verify your email address</h1>
                
                <p>Thank you for signing up for Cyberronin! To complete your registration and access all features, please verify your email address by clicking the button below.</p>
                
                <p style="text-align: center;">
                    <a href="{verification_url}" class="button">Verify Email Address</a>
                </p>
                
                <div class="link-fallback">
                    <p style="margin: 0 0 8px 0; font-size: 14px; color: #6b7280;">Or copy and paste this link:</p>
                    <a href="{verification_url}">{verification_url}</a>
                </div>
                
                <p style="margin-top: 24px; font-size: 14px; color: #6b7280;">
                    This link will expire in 24 hours. If you didn't create an account, you can safely ignore this email.
                </p>
                
                <div class="footer">
                    <p style="margin: 0;">© 2026 Cyberronin. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
Verify your email address

Thank you for signing up for Cyberronin! To complete your registration, please verify your email address by visiting:

{verification_url}

This link will expire in 24 hours.

If you didn't create an account, you can safely ignore this email.

© 2026 Cyberronin. All rights reserved.
        """.strip()
        
        return self.send_email(to_email, subject, html_content, text_content)
    
    def send_password_reset_email(
        self,
        to_email: str,
        reset_token: str,
        base_url: str = "http://localhost:8080",
    ) -> bool:
        """Send password reset email.
        
        Args:
            to_email: User's email address
            reset_token: The password reset token
            base_url: Base URL for the reset link
            
        Returns:
            True if sent successfully
        """
        reset_url = f"{base_url}/ui/reset-password?token={reset_token}"
        
        subject = "Reset your password - Cyberronin"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Reset your password</title>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    background-color: #f5f5f5;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 12px;
                    padding: 40px;
                }}
                h1 {{ color: #111827; font-size: 24px; }}
                p {{ color: #4b5563; font-size: 16px; line-height: 1.6; }}
                .button {{
                    display: inline-block;
                    background: #2563eb;
                    color: white;
                    text-decoration: none;
                    padding: 14px 28px;
                    border-radius: 8px;
                    font-weight: 500;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Reset your password</h1>
                <p>We received a request to reset your password. Click the button below to create a new password:</p>
                <p style="text-align: center;">
                    <a href="{reset_url}" class="button">Reset Password</a>
                </p>
                <p style="font-size: 14px; color: #6b7280;">
                    This link will expire in 1 hour. If you didn't request this, you can safely ignore this email.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
Reset your password

We received a request to reset your password. Visit this link to create a new password:

{reset_url}

This link will expire in 1 hour.

If you didn't request this, you can safely ignore this email.
        """.strip()
        
        return self.send_email(to_email, subject, html_content, text_content)


# Global instance for convenience
_email_service: Optional[EmailService] = None


def get_email_service() -> EmailService:
    """Get or create the global email service instance."""
    global _email_service
    if _email_service is None:
        _email_service = EmailService()
    return _email_service
