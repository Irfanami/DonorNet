import os
import sys

from twilio.rest import Client

sid = os.environ.get('TWILIO_ACCOUNT_SID')
token = os.environ.get('TWILIO_AUTH_TOKEN')
from_number = os.environ.get('TWILIO_FROM_NUMBER')

if len(sys.argv) < 2:
    print('Usage: python twilio_test.py <to_number>')
    sys.exit(1)

to_number = sys.argv[1]
body = 'Urgent blood request: please open the Bloodonor app to view details.'

if not sid or not token or not from_number:
    print('Missing Twilio credentials in environment')
    sys.exit(2)

client = Client(sid, token)
try:
    msg = client.messages.create(body=body, from_=from_number, to=to_number)
    print('SENT', msg.sid)
    print('status:', getattr(msg, 'status', 'unknown'))
    print('to:', getattr(msg, 'to', 'unknown'))
    print('from:', getattr(msg, 'from_', 'unknown'))
except Exception:
    print('ERROR sending SMS:')
    import traceback
    traceback.print_exc()
    sys.exit(3)
