#!/usr/bin/env python3
"""Run locally once to authorize the YouTube channel and obtain a refresh token."""
import argparse
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--client-secrets", required=True, help="Path to the OAuth Desktop App JSON downloaded from Google Cloud")
    args = parser.parse_args()
    flow = InstalledAppFlow.from_client_secrets_file(args.client_secrets, SCOPES)
    credentials = flow.run_local_server(
        host="localhost",
        port=0,
        access_type="offline",
        prompt="consent",
        authorization_prompt_message="Open this URL in your browser to authorize your YouTube channel: {url}",
        success_message="YouTube authorization completed. You can close this browser tab.",
    )
    if not credentials.refresh_token:
        raise SystemExit("No refresh token returned. Revoke this app's access in your Google Account and run again with prompt=consent.")
    print("\nYOUTUBE_REFRESH_TOKEN (copy this value directly into GitHub Actions Secrets):\n")
    print(credentials.refresh_token)
    print("\nDo not share this token in chat or commit it to GitHub.")
if __name__ == "__main__":
    main()
