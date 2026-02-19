from django.shortcuts import render
from .forms import DonorRegistration
from .models import DonorList
from .models import Notification, PatientRequest
from .models import CouponRedemption
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from .forms import PatientRequestForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User


#Donnor forms display
def donorregdisplay(request):
    forms = DonorRegistration()
    if request.method == 'POST':
        forms = DonorRegistration(request.POST)
        if forms.is_valid():
            forms.save()
            print(forms.errors)
            context_details ={
                'forms' : forms
            }
            #After donor registation donor details display
            return render(request, 'donor_reg_s.html', context_details)

    context = {
                'forms' : forms,
            }


    return render(request, 'donor_reg.html', context)


def donor_notifications(request, donor_id):
    """Show notifications for a donor (by donor id)."""
    donor = get_object_or_404(DonorList, id=donor_id)
    notes = Notification.objects.filter(donor=donor).order_by('-sent_at')
    return render(request, 'notifications.html', {'donor': donor, 'notifications': notes})


def accept_notification(request, notification_id):
    """Allow a donor to accept a notification. This assigns the request,
    marks notification accepted/read, and applies donation logic to donor.
    """
    notification = get_object_or_404(Notification, id=notification_id)
    # require logged-in donor and ensure it matches the notification
    if not request.user.is_authenticated:
        return redirect('donor_login')

    try:
        donor = request.user.donor_profile
    except Exception:
        return render(request, 'notification_accept.html', {'already': False, 'error': 'No donor profile linked.'})

    if notification.donor != donor:
        return render(request, 'notification_accept.html', {'already': False, 'error': 'This notification is not for you.'})

    req = notification.request

    if notification.accepted:
        return render(request, 'notification_accept.html', {'already': True, 'notification': notification})

    # assign and mark
    notification.accepted = True
    notification.read = True
    notification.save()

    req.assigned_donor = donor
    req.status = 'assigned'
    req.save()

    # mark donor as donated (sets unavailable and reward)
    donor.mark_donated()
    # prepare coupon message for donor
    coupon_msg = (
        f"Present this coupon (code: {donor.reward_code}) to receive {donor.reward_discount}% "
        f"discount on medicine at {req.hospital}. Please show this coupon together with the receipt from the blood bank after donating blood."
    )

    return render(request, 'notification_accept.html', {'already': False, 'notification': notification, 'coupon_message': coupon_msg})


def patient_request_new(request):
    """Create a new PatientRequest (report urgent need)."""
    if request.method == 'POST':
        form = PatientRequestForm(request.POST)
        if form.is_valid():
            pr = form.save()
            return render(request, 'patient_request_success.html', {'request_obj': pr})
    else:
        form = PatientRequestForm()
    return render(request, 'patient_request.html', {'form': form})


def account_login(request):
    """Login page supporting role selection: donor, patient, admin."""
    if request.method == 'POST':
        role = request.POST.get('role')
        email = request.POST.get('email')
        password = request.POST.get('password')
        # authenticate by email (username stored as email)
        try:
            user = User.objects.get(username=email)
        except User.DoesNotExist:
            user = None

        if user:
            user = authenticate(request, username=user.username, password=password)
            if user is not None:
                # admin role
                if role == 'admin' and user.is_staff:
                    login(request, user)
                    return redirect('/admin/')
                # donor role
                if role == 'donor':
                    # confirm user has donor profile
                    if hasattr(user, 'donor_profile'):
                        login(request, user)
                        return redirect('donor_dashboard')
                    else:
                        return render(request, 'login.html', {'error': 'No donor profile found for this account.'})
                # patient role: redirect to request page after login
                if role == 'patient':
                    login(request, user)
                    return redirect('patient_request_new')
        return render(request, 'login.html', {'error': 'Invalid credentials or role.'})
    return render(request, 'login.html')


def account_logout(request):
    logout(request)
    return redirect('/')


@login_required
def donor_dashboard(request):
    # ensure logged in user is donor
    user = request.user
    if not hasattr(user, 'donor_profile'):
        return HttpResponse('Not a donor account', status=403)
    donor = user.donor_profile
    notes = donor.notifications.order_by('-sent_at')
    return render(request, 'donor_dashboard.html', {'donor': donor, 'notifications': notes})


def donor_login_view(request):
    msg = None
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('donor_dashboard')
        else:
            msg = 'Invalid credentials'
    return render(request, 'donor_login.html', {'msg': msg})


def patient_login_view(request):
    """Simple patient login: authenticate by email/password and redirect to patient request page."""
    msg = None
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('patient_request_new')
        else:
            msg = 'Invalid credentials'
    return render(request, 'patient_login.html', {'msg': msg})


def donor_logout_view(request):
    logout(request)
    return redirect('dregsite')


@login_required
def donor_dashboard(request):
    # ensure user has a donor profile
    try:
        donor = request.user.donor_profile
    except Exception:
        return render(request, 'donor_dashboard.html', {'error': 'No donor profile linked to this account.'})

    notes = Notification.objects.filter(donor=donor).order_by('-sent_at')
    return render(request, 'donor_dashboard.html', {'donor': donor, 'notifications': notes})


def coupon_print(request, code):
    """Show printable coupon by reward code."""
    donor = get_object_or_404(DonorList, reward_code=code)
    return render(request, 'coupon_print.html', {'donor': donor})


def coupon_redeem(request, code):
    """Mark coupon redeemed and store redemption details."""
    donor = get_object_or_404(DonorList, reward_code=code)
    if request.method == 'POST':
        redeemed_by = request.POST.get('redeemed_by', '')
        receipt_info = request.POST.get('receipt_info', '')
        request_id = request.POST.get('request_id')
        linked_request = None
        if request_id:
            try:
                linked_request = PatientRequest.objects.get(id=int(request_id))
            except Exception:
                linked_request = None

        # create redemption record
        CouponRedemption.objects.create(donor=donor, request=linked_request, redeemed_by=redeemed_by, receipt_info=receipt_info)

        # mark reward used
        donor.reward_active = False
        donor.save()

        return render(request, 'coupon_redeemed.html', {'donor': donor})

    return redirect('coupon_print', code=code)

