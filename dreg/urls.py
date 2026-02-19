from django.urls import path
# include patient_request_new view
from .views import (
    donorregdisplay,
    donor_notifications,
    accept_notification,
    patient_request_new,
    account_login,
    account_logout,
    donor_dashboard,
    donor_login_view,
    donor_logout_view,
    patient_login_view,
    coupon_print,
    coupon_redeem,
)

urlpatterns = [
    path('', donorregdisplay, name='dregsite'),
    path('donors', donorregdisplay, name='dregdisplay'),
    path('notifications/<int:donor_id>/', donor_notifications, name='donor_notifications'),
    path('notifications/accept/<int:notification_id>/', accept_notification, name='accept_notification'),
    path('request/new/', patient_request_new, name='patient_request_new'),
    path('account/login/', account_login, name='account_login'),
    path('account/logout/', account_logout, name='account_logout'),
    path('account/dashboard/', donor_dashboard, name='donor_dashboard'),
    # Separate login pages
    path('account/login/donor/', donor_login_view, name='donor_login'),
    path('account/login/patient/', patient_login_view, name='patient_login'),
    path('account/logout/donor/', donor_logout_view, name='donor_logout'),
    # coupon print & redeem
    path('coupon/print/<code>/', coupon_print, name='coupon_print'),
    path('coupon/redeem/<code>/', coupon_redeem, name='coupon_redeem'),
]
