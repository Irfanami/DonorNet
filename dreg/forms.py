from django import forms
from django.forms import ModelForm
from .models import DonorList, PatientRequest
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password


# Donor registration form
class DonorRegistration(ModelForm):
    password1 = forms.CharField(required=True, widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(required=True, widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = DonorList
        exclude = ['available', 'last_donated', 'unavailable_until', 'reward_active', 'reward_code', 'reward_expires', 'reward_discount', 'user']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'required': 'True'}),
            'gender': forms.Select(attrs={'class': 'form-control', 'required': 'True'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'required': 'True'}),
            'blood_group': forms.Select(attrs={'class': 'form-control', 'required': 'True'}),
            'phone_number': forms.NumberInput(attrs={'class': 'form-control', 'required': 'True'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'required': 'True'}),
            'occupation': forms.TextInput(attrs={'class': 'form-control', 'required': 'True'}),
            'home_address': forms.Textarea(attrs={'class': 'form-control', 'required': 'True'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': 'Latitude (optional)'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': 'Longitude (optional)'}),
            'last_donate_date': forms.TextInput(attrs={'class': 'form-control', 'required': 'True'}),
            'any_diseases': forms.Select(attrs={'class': 'form-control', 'required': 'True'}),
            'allergies': forms.Select(attrs={'class': 'form-control', 'required': 'True'}),
            'cardiac': forms.Select(attrs={'class': 'form-control', 'required': 'True'}),
            'bleeding_disorders': forms.Select(attrs={'class': 'form-control', 'required': 'True'}),
            'hbsAg_hcv_hIV': forms.Select(attrs={'class': 'form-control', 'required': 'True'}),
        }

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        email = cleaned.get('email')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match')
        if p1:
            try:
                validate_password(p1)
            except Exception as e:
                self.add_error('password1', e)
        # ensure email unique among Users
        if email and User.objects.filter(username=email).exists():
            self.add_error('email', 'An account with this email already exists')
        return cleaned

    def save(self, commit=True):
        # create User and DonorList and link them
        data = self.cleaned_data
        password = data.get('password1')
        email = data.get('email')
        user = User.objects.create_user(username=email, email=email, password=password)
        donor = super().save(commit=False)
        donor.user = user
        if commit:
            donor.save()
        return donor


class PatientRequestForm(ModelForm):
    class Meta:
        model = PatientRequest
        fields = ['requester_name', 'blood_group', 'hospital', 'latitude', 'longitude', 'notes']
        widgets = {
            'requester_name': forms.TextInput(attrs={'class': 'form-control'}),
            'blood_group': forms.TextInput(attrs={'class': 'form-control'}),
            'hospital': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


