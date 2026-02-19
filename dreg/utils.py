import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def normalize_number(number, default_region='IN'):
    """Normalize a phone number string to E.164 using phonenumbers if available.
    Returns normalized string or None if invalid.
    """
    if not number:
        return None
    try:
        import phonenumbers
        s = str(number).strip()
        parsed = phonenumbers.parse(s, default_region)
        if not phonenumbers.is_valid_number(parsed):
            return None
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except Exception:
        # fallback: try to return digits with + if startswith country code
        s = str(number).strip()
        if s.startswith('+'):
            return s
        return None


def send_sms_via_twilio(to_number, body):
    """Send SMS via Twilio. Returns (True, sid) on success, (False, error) on failure."""
    if not (settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_FROM_NUMBER):
        logger.warning('Twilio not configured')
        return False, 'Twilio not configured'
    try:
        from twilio.rest import Client
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        msg = client.messages.create(body=body, from_=settings.TWILIO_FROM_NUMBER, to=to_number)
        sid = getattr(msg, 'sid', None)
        logger.info('Twilio message queued/sent: %s to %s', sid, to_number)
        return True, sid
    except Exception as e:
        logger.exception('Twilio send failed')
        return False, str(e)
