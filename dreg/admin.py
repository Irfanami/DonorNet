from django.contrib import admin
from .models import DonorList, PatientRequest, Notification


class DonorListShow(admin.ModelAdmin):
    list_display = ['name', 'blood_group', 'home_address', 'available', 'last_donated', 'reward_active']
    readonly_fields = ['reward_code', 'reward_discount', 'reward_expires']


class PatientRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'blood_group', 'hospital', 'status', 'created_at']
    list_filter = ['status']
    readonly_fields = ['latitude', 'longitude']


class NotificationAdmin(admin.ModelAdmin):
    list_display = ['donor', 'request', 'sent_at', 'read', 'accepted']
    list_filter = ['read', 'accepted']


admin.site.register(DonorList, DonorListShow)
admin.site.register(PatientRequest, PatientRequestAdmin)
admin.site.register(Notification, NotificationAdmin)
