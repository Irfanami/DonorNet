from django.shortcuts import render
from .forms import DonorSearch
from dreg .models import DonorList
from .models import SearchLogo
from django.shortcuts import redirect
from django.contrib import messages
from django.conf import settings
from dreg.models import PatientRequest, Notification
import threading

# attempt to import Twilio client if available
try:
    from twilio.rest import Client as TwilioClient
except Exception:
    TwilioClient = None


def searchdisplay(request):
    search_forms = DonorSearch()
    logo_img = SearchLogo.objects.get(logo_number=1)
    if request.method == 'POST':
        search_forms = DonorSearch(request.POST)
        if search_forms.is_valid():
            blood_group = search_forms.cleaned_data['select_blood_group']
            location = search_forms.cleaned_data['select_location']
            donor_filter = DonorList.objects.filter(blood_group=blood_group, home_address__icontains=location)
            context = {
                'donor_filter' : donor_filter
            }
            return render(request, 'donor_list.html', context)



    context = {
        'forms_search' : search_forms,
        'logo_img' : logo_img
    }
    return render(request, 'donor_search.html' ,context)




def donorlistdetail(request, email):
    email = email
    detail = DonorList()
    detail = DonorList.objects.get(email=email)
    context = {
        'details' : detail
    }
    return render(request, 'donor_l_d.html', context)


def donor_request(request, email):
    """Create a PatientRequest assigned to this donor and attempt to send an SMS notification.

    This view expects POST with fields: `requester_name`, `blood_group`, `hospital`.
    If Twilio settings are present (TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER)
    an SMS will be attempted; otherwise a Notification record will be created.
    """
    try:
        donor = DonorList.objects.get(email=email)
    except DonorList.DoesNotExist:
        messages.error(request, 'Donor not found.')
        return redirect('donorlistdetailsite', email=email)

    if request.method == 'POST':
        requester_name = request.POST.get('requester_name') or 'Anonymous'
        blood_group = request.POST.get('blood_group') or ''
        hospital = request.POST.get('hospital') or ''

        # Use donor coordinates when patient coordinates aren't provided
        lat = donor.latitude if donor.latitude is not None else 0.0
        lon = donor.longitude if donor.longitude is not None else 0.0

        pr = PatientRequest.objects.create(
            requester_name=requester_name,
            blood_group=blood_group,
            hospital=hospital,
            latitude=lat,
            longitude=lon,
            status='assigned',
            assigned_donor=donor,
        )

        # create Notification record
        Notification.objects.create(donor=donor, request=pr)

        # Attempt to send SMS via helper (normalize number first)
        from dreg.utils import normalize_number, send_sms_via_twilio

        recipient = None
        try:
            recipient = normalize_number(donor.phone_number, default_region='IN')
        except Exception:
            recipient = None

        body = f"Urgent blood request: {blood_group} needed at {hospital}. Please open the app to respond."
        sent_sms = False
        sms_info = None
        if recipient:
            # send SMS in background thread to avoid blocking the request
            def _send():
                ok, info = send_sms_via_twilio(recipient, body)
                if ok:
                    # could log success or update a DB field if desired
                    pass
            t = threading.Thread(target=_send, daemon=True)
            t.start()
            messages.success(request, 'Request created; SMS queued to donor.')
        else:
            messages.success(request, 'Request created; SMS not sent (invalid number or not configured).')

        return redirect('donorlistdetailsite', email=email)

    # If GET, redirect back to detail
    return redirect('donorlistdetailsite', email=email)
