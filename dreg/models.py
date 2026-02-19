from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import uuid
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.core.mail import send_mail
import math
from django.utils import timezone


#Donor resistration forms data table
class DonorList(models.Model):
    # link to auth user (created at registration)
    user = models.OneToOneField(User, blank=True, null=True, on_delete=models.SET_NULL, related_name='donor_profile')
    name = models.CharField(max_length = 50, blank=True, null=True)
    gender_choices=[
        ('male',"Male"),
        ("female","Female"),
    ]
    gender = models.CharField(
        max_length=6, blank=True, null=True,
        choices=gender_choices,
        )
    date_of_birth = models.DateField(blank=True, null=True)
    blood_choices=[
        ("a+ plasma" , "A+ PLASMA"),
        ("a- plasma" ,  "A- PLASMA"),
        ("b+ plasma" ,  "B+ PLASMA"),
        ("b- plasma" ,  "B- PLASMA"),
        ("o+ plasma" ,  "O+ PLASMA"),
        ("o- plasma" ,  "O- PLASMA"),
        ("ab+ plasma" , "AB+ PLASMA"),
        ("ab- plasma" , "AB- PLASMA"),
        ("a+" , "A+"),
        ("a-" , "A-"),
        ("b+" , "B+"),
        ("b-" , "B-"),
        ("o+" , "O+"),
        ("o-" , "O-"),
        ("ab+" , "AB+"),
        ("ab-" , "AB-"),

    ]
    blood_group = models.CharField(
        max_length=154, blank=True, null=True,
        choices=blood_choices
        )
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=100, blank=True, null=True, unique=True)
    occupation = models.CharField(max_length=10, blank=True, null=True)
    home_address = models.TextField(blank=True, null=True)
    # Geolocation fields (optional): store donor coordinates to enable nearby searches
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    last_donate_date = models.CharField(max_length=50, blank=True, null=True)
    any_diseases_choices=[
        ("yes","Yes"),
        ("no","No"),
    ]
    any_diseases = models.CharField(
        max_length=4, blank=True, null=True,
        choices=any_diseases_choices,
        )
    allergies_choices=[
        ("yes","Yes"),
        ("no","No"),
    ]
    allergies = models.CharField(
        max_length=4, blank=True, null=True,
        choices=allergies_choices,
        )
    cardiac_choices=[
        ("yes","Yes"),
        ("no", "No"),
    ]
    cardiac = models.CharField(
        max_length=4, blank=True, null=True,
        choices=cardiac_choices,
        )
    bleeding_disorders_choices=[
        ("yes","Yes"),
        ("no","No"),
    ]
    bleeding_disorders = models.CharField(
        max_length=4, blank=True, null=True,
        choices=bleeding_disorders_choices,
        )
    hbsAg_hcv_hIV_choices=[
        ("yes","Yes"),
        ("no","No"),
    ]
    hbsAg_hcv_hIV =models.CharField(
        max_length=4, blank=True, null=True,
        choices=hbsAg_hcv_hIV_choices,
        )

    # Availability and donation tracking
    available = models.BooleanField(default=True)
    last_donated = models.DateTimeField(blank=True, null=True)
    unavailable_until = models.DateTimeField(blank=True, null=True)

    # Reward (50% discount coupon) fields
    reward_active = models.BooleanField(default=False)
    reward_code = models.CharField(max_length=64, blank=True, null=True, unique=True)
    reward_expires = models.DateTimeField(blank=True, null=True)
    reward_discount = models.PositiveSmallIntegerField(default=50, editable=False)
    # Link to Django user account for donor authentication

    def __str__(self):
        return self.name

    def mark_donated(self):
        """Mark donor as having donated now: set unavailability for 6 months
        and grant a 50% discount coupon valid during that period.
        """
        now = timezone.now()
        self.last_donated = now
        # approximate 6 months as 182 days
        self.unavailable_until = now + timedelta(days=182)
        self.available = False

        # generate a unique reward code and set reward expiry to unavailable_until
        self.reward_code = uuid.uuid4().hex.upper()
        self.reward_active = True
        self.reward_expires = self.unavailable_until
        self.reward_discount = 50
        self.save()

    def is_currently_available(self):
        """Return True if donor is available to donate now."""
        if not self.available:
            # if unavailable_until passed, restore availability
            if self.unavailable_until and timezone.now() >= self.unavailable_until:
                self.available = True
                self.reward_active = False
                self.reward_code = None
                self.reward_expires = None
                self.save()
                return True
            return False
        return True


class PatientRequest(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('assigned', 'Assigned'),
        ('closed', 'Closed'),
    ]

    requester_name = models.CharField(max_length=100, blank=True, null=True)
    blood_group = models.CharField(max_length=50, blank=True, null=True)
    hospital = models.CharField(max_length=200, blank=True, null=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    assigned_donor = models.ForeignKey('DonorList', blank=True, null=True, on_delete=models.SET_NULL, related_name='assignments')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request {self.id} ({self.blood_group}) at {self.hospital}"


class Notification(models.Model):
    donor = models.ForeignKey('DonorList', on_delete=models.CASCADE, related_name='notifications')
    request = models.ForeignKey('PatientRequest', on_delete=models.CASCADE, related_name='notifications')
    sent_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)
    accepted = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification to {self.donor} for request {self.request_id}"


class CouponRedemption(models.Model):
    donor = models.ForeignKey('DonorList', on_delete=models.CASCADE, related_name='redemptions')
    request = models.ForeignKey('PatientRequest', blank=True, null=True, on_delete=models.SET_NULL, related_name='redemptions')
    redeemed_by = models.CharField(max_length=200, blank=True, null=True)
    receipt_info = models.TextField(blank=True, null=True)
    redeemed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Coupon {self.donor.reward_code} redeemed by {self.redeemed_by} at {self.redeemed_at}"


def haversine_km(lat1, lon1, lat2, lon2):
    # convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # Radius of earth in kilometers
    return c * r


@receiver(post_save, sender=PatientRequest)
def notify_nearby_donors(sender, instance, created, **kwargs):
    """When a PatientRequest is created, find nearby available donors and notify them."""
    if not created:
        return

    try:
        radius_km = getattr(settings, 'DONOR_NOTIFY_RADIUS_KM', 10)
        # find donors with coordinates
        donors = DonorList.objects.filter(latitude__isnull=False, longitude__isnull=False)
        notified = 0
        for donor in donors:
            # skip donors not available
            if not donor.is_currently_available():
                continue
            lat1 = float(donor.latitude)
            lon1 = float(donor.longitude)
            lat2 = float(instance.latitude)
            lon2 = float(instance.longitude)
            dist = haversine_km(lat1, lon1, lat2, lon2)
            if dist <= radius_km:
                # create Notification record
                Notification.objects.create(donor=donor, request=instance)
                notified += 1
                # send email if donor has email
                if donor.email:
                    subject = f"Urgent: Blood request nearby ({instance.blood_group})"
                    message = (
                        f"Dear {donor.name},\n\n"
                        f"A patient near you at {instance.hospital} needs {instance.blood_group}.\n"
                        f"Distance: {dist:.1f} km.\n"
                        f"Please visit the site to accept the request: [link]\n\n"
                        f"Thank you for your support."
                    )
                    try:
                        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [donor.email])
                    except Exception:
                        # silently ignore email errors; admin can review notifications
                        pass
        # Optionally log or notify admin
    except Exception:
        # avoid breaking request creation; errors can be investigated later
        pass



