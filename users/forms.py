import re
import bcrypt
from django import forms
from .models import UserRegistrationModel


class UserRegistrationForm(forms.ModelForm):
    name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your full name'}),
    )
    loginid = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Choose a login ID'}),
    )
    password = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.PasswordInput(attrs={'placeholder': 'Min 8 chars, upper + lower + digit'}),
    )
    email = forms.EmailField(
        max_length=150,
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
    )
    mobile = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': '10-digit phone number'}),
    )
    locality = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Your locality'}),
    )
    state = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Your state'}),
    )

    class Meta:
        model = UserRegistrationModel
        fields = ['name', 'loginid', 'password', 'email', 'mobile', 'locality', 'state']

    # --- Server-side validation ---

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise forms.ValidationError('Name is required.')
        if not re.match(r'^[a-zA-Z\s]+$', name):
            raise forms.ValidationError('Name must contain only letters and spaces.')
        if len(name) < 2:
            raise forms.ValidationError('Name must be at least 2 characters.')
        return name

    def clean_loginid(self):
        loginid = self.cleaned_data.get('loginid', '').strip()
        if not loginid:
            raise forms.ValidationError('Login ID is required.')
        if not re.match(r'^[a-zA-Z0-9_]+$', loginid):
            raise forms.ValidationError('Login ID can only contain letters, numbers, and underscores.')
        if len(loginid) < 3:
            raise forms.ValidationError('Login ID must be at least 3 characters.')
        if UserRegistrationModel.objects.filter(loginid=loginid).exists():
            raise forms.ValidationError('This Login ID is already taken. Please choose another.')
        return loginid

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not email:
            raise forms.ValidationError('Email is required.')
        # Django's EmailField already validates format, but let's be explicit
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise forms.ValidationError('Please enter a valid email address (e.g., you@example.com).')
        # Block disposable/fake email domains
        blocked_domains = ['tempmail.com', 'throwaway.email', 'guerrillamail.com', 'mailinator.com', 'yopmail.com']
        domain = email.split('@')[1]
        if domain in blocked_domains:
            raise forms.ValidationError('Disposable email addresses are not allowed. Please use a real email.')
        if UserRegistrationModel.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered. Please use a different email or sign in.')
        return email

    def clean_password(self):
        password = self.cleaned_data.get('password', '')
        if len(password) < 8:
            raise forms.ValidationError('Password must be at least 8 characters long.')
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError('Password must contain at least one uppercase letter (A-Z).')
        if not re.search(r'[a-z]', password):
            raise forms.ValidationError('Password must contain at least one lowercase letter (a-z).')
        if not re.search(r'[0-9]', password):
            raise forms.ValidationError('Password must contain at least one digit (0-9).')
        return password

    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile', '').strip()
        if not mobile:
            raise forms.ValidationError('Phone number is required.')
        # Remove any spaces or dashes
        mobile = re.sub(r'[\s\-]', '', mobile)
        if not re.match(r'^[6-9]\d{9}$', mobile):
            raise forms.ValidationError('Please enter a valid 10-digit Indian phone number (starting with 6-9).')
        if UserRegistrationModel.objects.filter(mobile=mobile).exists():
            raise forms.ValidationError('This phone number is already registered. Please use a different number.')
        return mobile

    def save(self, commit=True):
        user = super().save(commit=False)
        # Hash the password with bcrypt before storing
        raw_password = self.cleaned_data['password']
        hashed = bcrypt.hashpw(raw_password.encode('utf-8'), bcrypt.gensalt())
        user.password = hashed.decode('utf-8')
        # Auto-activate the account
        user.status = 'activated'
        if commit:
            user.save()
        return user