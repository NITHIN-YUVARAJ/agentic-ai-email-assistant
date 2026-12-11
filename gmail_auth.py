import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scopes needed to read messages, modify read/starred labels, and create drafts
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


def get_gmail_service(
    credentials_path: str = "credentials.json",
    token_path: str = "token.json",
):
    """
    Authenticate with Gmail using OAuth 2.0 and return an authorized Gmail API service.
    """
    creds = None

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(
                    f"Missing '{credentials_path}'. Download your OAuth Desktop client JSON from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, "w", encoding="utf-8") as token_file:
            token_file.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


if __name__ == "__main__":
    service = get_gmail_service()
    profile = service.users().getProfile(userId="me").execute()
    print("Connected to Gmail successfully!")
    print("Email Address:", profile.get("emailAddress"))
    print("Total Messages:", profile.get("messagesTotal"))