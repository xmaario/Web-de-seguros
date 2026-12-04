"""Send a plain-text outreach email from mario@unpackinsurance.com through Brevo.

Plain text keeps links exactly as written (no Gmail redirect, no Brevo click
redirect) and Brevo signs it with DKIM for unpackinsurance.com (DMARC pass).
The Brevo API key is injected by the session proxy for api.brevo.com.

Usage: python3 tools/send_email.py TO "Subject" body.txt
"""
import json, ssl, sys, urllib.request, os

to, subject, body_file = sys.argv[1], sys.argv[2], sys.argv[3]
body = open(body_file, encoding="utf-8").read()
payload = {
    "sender": {"name": "Mario González Ordóñez", "email": "mario@unpackinsurance.com"},
    "replyTo": {"email": "mario@unpackinsurance.com"},
    "to": [{"email": to}],
    "bcc": [{"email": "unpackinsurance@gmail.com"}],  # copy for our records
    "subject": subject,
    "textContent": body,
}
req = urllib.request.Request(
    "https://api.brevo.com/v3/smtp/email",
    data=json.dumps(payload).encode(),
    headers={"api-key": "proxy-injected", "content-type": "application/json"},
)
ctx = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
print(urllib.request.urlopen(req, context=ctx).read().decode())
