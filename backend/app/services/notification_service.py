"""
Shiksha Nigrani - Multi-Channel Notification Service & Mock Gateways
Handles In-App notification records, mock SMS/OTP logging, and transactional email alerts.
"""
import logging
from typing import Optional
from sqlalchemy.orm import Session
from app.models.governance import Notification
from app.core.config import settings

logger = logging.getLogger("shiksha_nigrani.notifications")


class NotificationService:
    @staticmethod
    def send_notification(
        db: Session,
        user_id: str,
        title: str,
        message: str,
        notification_type: str = "IN_APP",
        link_url: Optional[str] = None
    ) -> Notification:
        """
        Creates persistent in-app notification record and routes through mock SMS/Email if applicable.
        """
        notif = Notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
            link_url=link_url
        )
        db.add(notif)
        db.commit()
        db.refresh(notif)

        if notification_type in ["SMS", "ALL"]:
            NotificationService.dispatch_mock_sms(user_id, message)
        if notification_type in ["EMAIL", "ALL"]:
            NotificationService.dispatch_mock_email(user_id, title, message)

        return notif

    @staticmethod
    def dispatch_mock_sms(recipient: str, message: str) -> None:
        """Logs simulated SMS dispatch without making live billable gateway calls."""
        logger.info(f"[MOCK SMS GATEWAY] To: {recipient} | Text: {message}")

    @staticmethod
    def dispatch_mock_email(recipient: str, subject: str, body: str) -> None:
        """Logs simulated Email dispatch."""
        logger.info(f"[MOCK EMAIL GATEWAY] To: {recipient} | Subject: {subject}")
