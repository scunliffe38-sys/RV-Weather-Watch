"""Send the email from a shared RV mailbox via Microsoft Graph (app-only auth).

Needs an Entra ID app registration with Mail.Send (application), limited to the shared
mailbox by an application access policy. Credentials come from environment variables:
GRAPH_TENANT_ID, GRAPH_CLIENT_ID, GRAPH_CLIENT_SECRET.
"""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request


def _token() -> str:
    tenant = os.environ["GRAPH_TENANT_ID"]
    data = urllib.parse.urlencode({
        "client_id": os.environ["GRAPH_CLIENT_ID"],
        "client_secret": os.environ["GRAPH_CLIENT_SECRET"],
        "scope": "https://graph.microsoft.com/.default",
        "grant_type": "client_credentials",
    }).encode()
    req = urllib.request.Request(f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token", data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["access_token"]


def send(sender: str, to: list[str], subject: str, html_body: str) -> None:
    msg = {"message": {"subject": subject, "body": {"contentType": "HTML", "content": html_body},
                       "toRecipients": [{"emailAddress": {"address": a}} for a in to]},
           "saveToSentItems": True}
    req = urllib.request.Request(
        f"https://graph.microsoft.com/v1.0/users/{urllib.parse.quote(sender)}/sendMail",
        data=json.dumps(msg).encode(), method="POST",
        headers={"Authorization": f"Bearer {_token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        if r.status != 202:
            raise RuntimeError(f"Graph sendMail returned {r.status}")
