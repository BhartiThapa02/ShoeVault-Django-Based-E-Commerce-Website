"""
Admin Login Troubleshooting Script
This script helps diagnose and fix admin login issues.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shoe_store.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from django.db import connection

User = get_user_model()

def check_database():
    """Check if database connection is working"""
    print("=" * 50)
    print("Checking Database Connection...")
    print("=" * 50)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            print("[OK] Database connection successful!")
            return True
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
        print("\nPlease check:")
        print("1. MySQL server is running")
        print("2. Database credentials in settings.py")
        print("3. Database 'shoevault_db' exists")
        return False

def check_users():
    """Check if any users exist"""
    print("\n" + "=" * 50)
    print("Checking Users...")
    print("=" * 50)
    try:
        users = User.objects.all()
        user_count = users.count()
        print(f"Total users in database: {user_count}")
        
        if user_count == 0:
            print("[ERROR] No users found!")
            return False
        
        superusers = User.objects.filter(is_superuser=True)
        superuser_count = superusers.count()
        print(f"Superusers: {superuser_count}")
        
        if superuser_count == 0:
            print("[ERROR] No superusers found!")
            print("\nYou need to create a superuser to access admin panel.")
            return False
        
        print("\nExisting superusers:")
        for user in superusers:
            print(f"  - Username: {user.username}, Email: {user.email}, Active: {user.is_active}")
        
        return True
    except Exception as e:
        print(f"[ERROR] Error checking users: {e}")
        return False

def create_superuser():
    """Create a new superuser"""
    print("\n" + "=" * 50)
    print("Create New Superuser")
    print("=" * 50)
    
    username = input("Enter username (default: admin): ").strip() or "admin"
    email = input("Enter email (optional): ").strip()
    password = input("Enter password: ").strip()
    
    if not password:
        print("[ERROR] Password cannot be empty!")
        return False
    
    try:
        # Check if user already exists
        if User.objects.filter(username=username).exists():
            print(f"[ERROR] User '{username}' already exists!")
            update = input("Do you want to update this user to superuser? (y/n): ").strip().lower()
            if update == 'y':
                user = User.objects.get(username=username)
                user.is_superuser = True
                user.is_staff = True
                user.is_active = True
                user.set_password(password)
                if email:
                    user.email = email
                user.save()
                print(f"[OK] User '{username}' updated to superuser!")
                return True
            return False
        
        # Create new superuser
        user = User.objects.create_superuser(
            username=username,
            email=email or f"{username}@example.com",
            password=password
        )
        print(f"[OK] Superuser '{username}' created successfully!")
        return True
    except Exception as e:
        print(f"[ERROR] Error creating superuser: {e}")
        return False

def reset_password():
    """Reset password for existing user"""
    print("\n" + "=" * 50)
    print("Reset User Password")
    print("=" * 50)
    
    username = input("Enter username: ").strip()
    if not username:
        print("[ERROR] Username cannot be empty!")
        return False
    
    try:
        user = User.objects.get(username=username)
        print(f"Found user: {user.username} (Email: {user.email})")
        
        password = input("Enter new password: ").strip()
        if not password:
            print("[ERROR] Password cannot be empty!")
            return False
        
        user.set_password(password)
        user.is_superuser = True
        user.is_staff = True
        user.is_active = True
        user.save()
        print(f"[OK] Password reset successfully for '{username}'!")
        return True
    except User.DoesNotExist:
        print(f"[ERROR] User '{username}' not found!")
        return False
    except Exception as e:
        print(f"[ERROR] Error resetting password: {e}")
        return False

def main():
    print("\n" + "=" * 50)
    print("ShoeVault Admin Login Troubleshooter")
    print("=" * 50)
    
    # Check database
    if not check_database():
        print("\nPlease fix database connection issues first!")
        return
    
    # Check users
    has_users = check_users()
    
    print("\n" + "=" * 50)
    print("Options:")
    print("=" * 50)
    print("1. Create new superuser")
    print("2. Reset password for existing user")
    print("3. List all users")
    print("4. Exit")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        create_superuser()
    elif choice == "2":
        reset_password()
    elif choice == "3":
        print("\n" + "=" * 50)
        print("All Users:")
        print("=" * 50)
        users = User.objects.all()
        for user in users:
            print(f"Username: {user.username}")
            print(f"  Email: {user.email}")
            print(f"  Superuser: {user.is_superuser}")
            print(f"  Staff: {user.is_staff}")
            print(f"  Active: {user.is_active}")
            print()
    elif choice == "4":
        print("Exiting...")
    else:
        print("Invalid choice!")
    
    print("\n" + "=" * 50)
    print("Troubleshooting Tips:")
    print("=" * 50)
    print("1. Make sure MySQL server is running")
    print("2. Verify database credentials in shoe_store/settings.py")
    print("3. Run migrations: python manage.py migrate")
    print("4. Clear browser cookies if login still fails")
    print("5. Try accessing: http://127.0.0.1:8000/admin/")
    print("6. Check Django server logs for errors")
    print("=" * 50)

if __name__ == "__main__":
    main()

