"""Google OAuth handler.

First run: opens a browser asking you to authorize the app.
After that: token.json is saved and used silently.
"""

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# What our app is allowed to do with the user's Google account
SCOPES = [
    "https://www.googleapis.com/auth/forms.body",   # create/edit forms
    "https://www.googleapis.com/auth/drive.file",   # manage files we create
]

CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
TOKEN_PATH = os.getenv("GOOGLE_TOKEN_PATH", "token.json")


def get_credentials() -> Credentials:
    """Return valid credentials, running the OAuth flow if needed."""
    creds = None
    token_file = Path(TOKEN_PATH)

    # Try to load saved token from previous run
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)

    # If token is missing or expired, refresh or re-authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not Path(CREDENTIALS_PATH).exists():
                raise FileNotFoundError(
                    f"Missing {CREDENTIALS_PATH}. Download OAuth credentials "
                    f"from Google Cloud Console (Desktop app)."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)  # opens browser
        # Save for next time
        token_file.write_text(creds.to_json())

    return creds


_forms_service = None


def forms_service():
    """Get the Forms API client (lazy-loaded)."""
    global _forms_service
    if _forms_service is None:
        _forms_service = build("forms", "v1", credentials=get_credentials())
    return _forms_service