"""
Quick script to reset admin password
Usage: python reset_admin_password.py
"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shoe_store.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Get username from command line or use default
username = sys.argv[1] if len(sys.argv) > 1 else 'bharti'
new_password = sys.argv[2] if len(sys.argv) > 2 else None

try:
    user = User.objects.get(username=username)
    print(f"Found user: {user.username}")
    print(f"Email: {user.email}")
    print(f"Is Superuser: {user.is_superuser}")
    print(f"Is Staff: {user.is_staff}")
    print(f"Is Active: {user.is_active}")
    
    if not new_password:
        new_password = input(f"\nEnter new password for '{username}': ").strip()
    
    if new_password:
        user.set_password(new_password)
        user.is_superuser = True
        user.is_staff = True
        user.is_active = True
        user.save()
        print(f"\n[SUCCESS] Password reset successfully for '{username}'!")
        print(f"You can now login with:")
        print(f"  Username: {username}")
        print(f"  Password: {new_password}")
    else:
        print("\n[ERROR] Password cannot be empty!")
        
except User.DoesNotExist:
    print(f"[ERROR] User '{username}' not found!")
    print("\nAvailable users:")
    for u in User.objects.all():
        print(f"  - {u.username} (superuser: {u.is_superuser})")
except Exception as e:
    print(f"[ERROR] {e}")

