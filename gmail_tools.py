import base64
from email.message import EmailMessage
from gmail_auth import get_gmail_service


def _extract_body(payload: dict) -> str:
    """Extract plain text body from a Gmail message payload."""
    if not payload:
        return ""

    body_data = payload.get("body", {}).get("data")
    if body_data:
        return base64.urlsafe_b64decode(body_data).decode("utf-8", errors="replace").strip()

    for part in payload.get("parts", []):
        mime_type = part.get("mimeType", "")
        part_data = part.get("body", {}).get("data")
        if mime_type == "text/plain" and part_data:
            return base64.urlsafe_b64decode(part_data).decode("utf-8", errors="replace").strip()
        if part.get("parts"):
            nested = _extract_body(part)
            if nested:
                return nested

    return ""


def _format_message(service, msg_id: str, include_body: bool = False) -> dict:
    """Fetch metadata (and optionally body) for a Gmail message ID."""
    msg = service.users().messages().get(
        userId="me",
        id=msg_id,
        format="full" if include_body else "metadata",
        metadataHeaders=["From", "Subject", "Date"],
    ).execute()

    payload = msg.get("payload", {})
    headers = {h["name"]: h["value"] for h in payload.get("headers", [])}
    labels = msg.get("labelIds", [])

    data = {
        "id": msg.get("id"),
        "thread_id": msg.get("threadId"),
        "sender": headers.get("From", "Unknown"),
        "subject": headers.get("Subject", "(No Subject)"),
        "date": headers.get("Date", ""),
        "snippet": msg.get("snippet", ""),
        "is_unread": "UNREAD" in labels,
        "is_starred": "STARRED" in labels,
    }

    if include_body:
        data["body"] = _extract_body(payload)[:1500]

    return data


def gmail_search_emails(query: str, max_results: int = 10) -> list[dict]:
    """
    Search real Gmail messages using Gmail search syntax (e.g., sender name, keyword, 'from:john').
    """
    service = get_gmail_service()
    res = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results,
    ).execute()
    messages = res.get("messages", [])
    return [_format_message(service, m["id"], include_body=False) for m in messages]


def gmail_get_unread_emails(max_results: int = 10) -> list[dict]:
    """
    Retrieve unread emails from the user's real Gmail inbox.
    """
    service = get_gmail_service()
    res = service.users().messages().list(
        userId="me",
        labelIds=["UNREAD"],
        maxResults=max_results,
    ).execute()
    messages = res.get("messages", [])
    return [_format_message(service, m["id"], include_body=False) for m in messages]


def gmail_get_starred_emails(max_results: int = 10) -> list[dict]:
    """
    Retrieve starred emails from the user's real Gmail inbox.
    """
    service = get_gmail_service()
    res = service.users().messages().list(
        userId="me",
        labelIds=["STARRED"],
        maxResults=max_results,
    ).execute()
    messages = res.get("messages", [])
    return [_format_message(service, m["id"], include_body=False) for m in messages]


def gmail_mark_as_read(message_id: str) -> bool:
    """
    Mark a real Gmail message as read by removing the UNREAD label.
    """
    service = get_gmail_service()
    service.users().messages().modify(
        userId="me",
        id=message_id,
        body={"removeLabelIds": ["UNREAD"]},
    ).execute()
    return True


def gmail_star_email(message_id: str, starred: bool = True) -> bool:
    """
    Star or unstar a real Gmail message using the STARRED label.
    """
    service = get_gmail_service()
    body = {"addLabelIds": ["STARRED"]} if starred else {"removeLabelIds": ["STARRED"]}
    service.users().messages().modify(
        userId="me",
        id=message_id,
        body=body,
    ).execute()
    return True


def gmail_create_draft(recipient_email: str, subject: str, body: str) -> str:
    """
    Create a draft email inside the user's real Gmail account.
    """
    service = get_gmail_service()
    message = EmailMessage()
    message["To"] = recipient_email
    message["Subject"] = subject
    message.set_content(body)

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    draft = service.users().drafts().create(
        userId="me",
        body={"message": {"raw": encoded_message}},
    ).execute()
    return draft.get("id", "")