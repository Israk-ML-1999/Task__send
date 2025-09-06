"""
This script automates sending signNow document group invites to a list of
email addresses stored in a plain‑text file.  It is based on the original
``2.py`` script supplied by the user, but it generalizes the payload so
that each invite is addressed to the current recipient from the list
instead of hard‑coding a single email.  All configuration values such as
the group ID, document ID, subject line, message body and branding ID are
exposed at the top of the file for easy editing.

Before running this script you must obtain a valid CSRF token, bearer
authorization token and cookie string from your active signNow session.
These can be extracted from your browser’s developer tools after
successfully logging into app.signnow.com.  Replace the placeholder
values in the ``CSRF_TOKEN``, ``AUTHORIZATION_BEARER`` and
``COOKIE_STRING`` variables below with your own values.  If any of these
values expire you will need to refresh them by logging in again and
copying the new tokens.

Running this script will send email invitations, which is an external
side effect.  Make sure you understand who will receive these invites
before executing it.  It is a good idea to test with a small set of
addresses or dummy accounts first.
"""

import json
import time
from pathlib import Path
from typing import List

import requests


# === USER CONFIGURATION ===
# Group ID of the document group you wish to invite recipients to.
# You can find this ID in the URL when viewing the group in signNow.
GROUP_ID: str = "deac80dc2cd445ba50dcd0c7d3d3c4994a3645f"

# Document ID inside the group to which the recipients will sign.
DOCUMENT_ID: str = "bdeac80dc2cd445ba50dcd0c7d3d3c4994a3645f"

# Subject and message that will appear in the invitation email.
INVITE_SUBJECT: str = "fgfg"
INVITE_MESSAGE: str = "dfggdf"

# Brand ID controls custom branding for your organisation (optional).
BRAND_ID: str = "f403197bda9365ba4b30f8bc6046e4be6a4c3611"

# Path to the file containing one email per line.
RECIPIENT_FILE: str = "recipients.txt"

# Delay between API calls in seconds to avoid hitting rate limits.
REQUEST_DELAY: float = 1.0

# The completion and CC email lists.  These addresses will receive a
# notification when all signers have completed the document.  You can
# customise or leave them empty (but still provide a list).
COMPLETION_EMAILS: List[str] = ["error505ok@gmail.com"]
CC_EMAILS: List[str] = ["nazmul.bd004@aol.com"]


# === AUTHENTICATION VALUES (OBTAIN FROM BROWSER DEVTOOLS) ===
# CSRF token retrieved from the signNow webapp (from a request header).
CSRF_TOKEN: str = ""  # <-- Replace with your CSRF token

# Bearer token obtained from the network requests in developer tools.
AUTHORIZATION_BEARER: str = ""  # <-- Replace with your Bearer token

# Copy your full cookie string from Request Headers → cookie.  This may
# contain a very long string; paste it verbatim between the triple quotes.
COOKIE_STRING: str = """"""  # <-- Replace with your cookie string


def load_recipients(path: str) -> List[str]:
    """Read email addresses from a plain text file.

    Each line in the file should contain a single email address.  Blank
    lines or lines consisting only of whitespace are ignored.

    Args:
        path: Path to the text file containing email addresses.

    Returns:
        A list of cleaned email addresses.
    """
    emails: List[str] = []
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            email = line.strip()
            if email:
                emails.append(email)
    return emails


def parse_cookie_string(cookie_string: str) -> dict:
    """Convert a raw cookie header string to a dictionary.

    Args:
        cookie_string: The entire Cookie header copied from your browser.

    Returns:
        A dictionary suitable for passing to ``requests``.
    """
    cookies: dict = {}
    for part in cookie_string.split(";"):
        if "=" in part:
            key, value = part.strip().split("=", 1)
            cookies[key] = value
    return cookies


def build_payload(email: str) -> dict:
    """Construct the JSON payload for the invite API.

    This helper function inserts the current recipient email into the
    appropriate fields of the invite payload.  Modify this function if you
    need to customise other aspects of the payload.

    Args:
        email: The recipient's email address.

    Returns:
        A dictionary representing the JSON body of the request.
    """
    return {
        "invite_steps": [
            {
                "order": 1,
                "invite_emails": [
                    {
                        "email": email,
                        "subject": INVITE_SUBJECT,
                        "message": INVITE_MESSAGE,
                        "expiration_days": 30,
                        "reminder": {
                            "remind_after": 0,
                            "remind_before": 0,
                            "remind_repeat": 0,
                        },
                    }
                ],
                "invite_actions": [
                    {
                        "role_name": "Recipient 1",
                        "email": email,
                        "action": "sign",
                        "document_id": DOCUMENT_ID,
                        "allow_reassign": False,
                        "decline_by_signature": False,
                        "authentication": {"type": None},
                    }
                ],
                "invite_sms": [],
            }
        ],
        "completion_emails": [
            {"email": addr} for addr in COMPLETION_EMAILS
        ],
        "on_complete": "document_and_attachments",
        "cc": CC_EMAILS,
        "sign_as_merged": True,
        "brand_id": BRAND_ID,
        "client_timestamp": int(time.time()),
    }


def send_invite(email: str, session: requests.Session, url: str) -> None:
    """Send a document group invite to a single recipient.

    Args:
        email: Recipient email address.
        session: Preconfigured requests session with headers and cookies.
        url: Endpoint URL for sending invites.
    """
    payload = build_payload(email)
    response = session.post(url, json=payload)
    if response.status_code == 200:
        print(f"[✅ Sent] Invite sent to {email}")
    else:
        print(
            f"[❌ Error] {email} → {response.status_code}: {response.text[:200]}"
        )


def main() -> None:
    """Main entry point for sending invites to all recipients."""
    # Load recipients from file
    recipient_path = Path(RECIPIENT_FILE)
    if not recipient_path.exists():
        raise FileNotFoundError(
            f"Recipient file not found: {recipient_path.resolve()}"
        )
    recipients = load_recipients(str(recipient_path))
    print(f"Loaded {len(recipients)} recipient(s).")

    # Build base URL
    url = (
        f"https://app.signnow.com/api/documentgroup/{GROUP_ID}/groupinvite"
    )

    # Prepare session with headers and cookies
    session = requests.Session()
    session.headers.update(
        {
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "origin": "https://app.signnow.com",
            "referer": f"https://app.signnow.com/api/documentgroup/{GROUP_ID}/groupinvite",
            "user-agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/139.0.0.0 Safari/537.36"
            ),
            "authorization": f"Bearer {AUTHORIZATION_BEARER}",
            "x-csrf-token": CSRF_TOKEN,
        }
    )
    # Attach cookies parsed from COOKIE_STRING
    session.cookies.update(parse_cookie_string(COOKIE_STRING))

    # Loop through recipients and send invites
    for recipient_email in recipients:
        send_invite(recipient_email, session, url)
        # Delay between requests to avoid hitting rate limits
        time.sleep(REQUEST_DELAY)


if __name__ == "__main__":
    main()
