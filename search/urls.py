from django.urls import path
from .views import searchdisplay, donorlistdetail, donor_request

urlpatterns = [
    path('', searchdisplay, name='searchsite1'),
    path('donorlist/', searchdisplay, name='donorlistsite'),
    path('donorlist/donorlistdetail/<email>/', donorlistdetail, name='donorlistdetailsite'),
    path('donorlist/donor_request/<email>/', donor_request, name='donor_request'),
]