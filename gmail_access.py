import google.auth
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os

# Define the scope for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_credentials(email):
    # Find the path to the credentials file
    creds = None
    if os.path.exists(f'tokens/{email}.json'):
        creds = Credentials.from_authorized_user_file(f'tokens/{email}.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(google.auth.transport.requests.Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open(f'tokens/{email}.json', 'w') as token:
            token.write(creds.to_json())
    return creds

def get_gmail_service(email):
    creds = get_credentials(email)
    service = build('gmail', 'v1', credentials=creds)
    return service

def list_messages(service, user_id='me'):
    results = service.users().messages().list(userId=user_id, q='is:unread').execute()
    return results.get('messages', [])

if __name__ == '__main__':
    email = input("Enter the Gmail email address: ")
    service = get_gmail_service(email)
    messages = list_messages(service)
    for message in messages:
        print(f"Subject: {message['threadId']}")
