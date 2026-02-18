#!/usr/bin/env python3
import os
import secrets

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bbauet.settings')
import django
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

users = list(User.objects.filter(is_superuser=True))
if not users:
    print('NO_SUPERUSERS_FOUND')
else:
    for u in users:
        pw = secrets.token_urlsafe(12)
        u.set_password(pw)
        u.save()
        print(f"{u.username} {pw}")
