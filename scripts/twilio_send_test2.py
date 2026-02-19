from dreg.models import DonorList
from dreg.utils import normalize_number, send_sms_via_twilio

def run():
    email='girishpatilm22@gmail.com'
    donor=DonorList.objects.filter(email=email).first()
    print('donor phone raw:', donor.phone_number)
    recipient = normalize_number(donor.phone_number, default_region='IN')
    print('normalized:', recipient)
    ok, info = send_sms_via_twilio(recipient, 'Test message from Bloodonor')
    print('sent?', ok, 'info=', info)

if __name__ == '__main__':
    run()
