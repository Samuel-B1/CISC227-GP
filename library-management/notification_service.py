_notifications = []


def is_service_available() -> bool:
    return True


def send_notification(recipient: str, subject: str, message: str) -> bool:
    if not all(
        isinstance(value, str) and value.strip()
        for value in (recipient, subject, message)
    ):
        return False

    if not is_service_available():
        return False

    _notifications.append({
        "recipient": recipient,
        "subject": subject,
        "message": message
    })
    return True


def get_notifications() -> list:
    return [notification.copy() for notification in _notifications]


def clear_notifications() -> None:
    _notifications.clear()