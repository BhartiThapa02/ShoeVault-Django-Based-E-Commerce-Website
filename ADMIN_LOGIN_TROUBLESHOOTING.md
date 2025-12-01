# Admin Login Troubleshooting Guide

## Quick Fixes

### 1. Reset Your Password

If you've forgotten your password or can't log in, use the reset script:

```bash
python reset_admin_password.py
```

Or specify username and password:
```bash
python reset_admin_password.py bharti your_new_password
```

### 2. Create a New Superuser

If you don't have a superuser account:

```bash
python manage.py createsuperuser
```

### 3. Check Existing Users

Run the troubleshooting script:
```bash
python fix_admin.py
```

## Common Issues and Solutions

### Issue 1: "Please enter the correct username and password"

**Solutions:**
1. **Reset your password:**
   ```bash
   python reset_admin_password.py
   ```

2. **Verify your username:**
   - Your current username is: `bharti`
   - Make sure you're typing it correctly (case-sensitive)

3. **Clear browser cookies:**
   - Open browser settings
   - Clear cookies for `127.0.0.1:8000`
   - Try logging in again

### Issue 2: Database Connection Error

**Check:**
1. MySQL server is running
2. Database credentials in `shoe_store/settings.py` are correct
3. Database `shoevault_db` exists

**Fix:**
```bash
# Create database if it doesn't exist
mysql -u root -p
CREATE DATABASE shoevault_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit

# Run migrations
python manage.py migrate
```

### Issue 3: "No such user" or User doesn't exist

**Solution:**
```bash
python manage.py createsuperuser
```

### Issue 4: User exists but can't access admin

**Check user status:**
```bash
python fix_admin.py
# Choose option 3 to list all users
```

**Fix:**
```bash
python reset_admin_password.py
# This will also ensure user is superuser and staff
```

### Issue 5: Session/Cookie Issues

**Solutions:**
1. Clear browser cache and cookies
2. Try incognito/private browsing mode
3. Try a different browser
4. Check if cookies are enabled

### Issue 6: CSRF Token Error

**Solutions:**
1. Make sure you're accessing: `http://127.0.0.1:8000/admin/`
2. Don't use `localhost`, use `127.0.0.1`
3. Clear browser cookies
4. Make sure `DEBUG = True` in settings.py

## Step-by-Step Login Process

1. **Start the server:**
   ```bash
   python manage.py runserver
   ```

2. **Open browser:**
   - Go to: `http://127.0.0.1:8000/admin/`

3. **Login credentials:**
   - Username: `bharti` (or your username)
   - Password: (use the password you set)

4. **If login fails:**
   - Reset password: `python reset_admin_password.py`
   - Try again with new password

## Verify Your Setup

Run this to check everything:
```bash
python fix_admin.py
```

This will show:
- Database connection status
- Number of users
- Superuser accounts
- User details

## Still Having Issues?

1. **Check Django logs** in the terminal where you ran `runserver`
2. **Verify database:**
   ```bash
   python manage.py dbshell
   SELECT * FROM auth_user;
   ```
3. **Check if migrations are applied:**
   ```bash
   python manage.py showmigrations
   ```
4. **Recreate superuser:**
   ```bash
   python manage.py createsuperuser
   ```

## Current User Status

Based on the last check:
- ✅ Database connection: Working
- ✅ User exists: `bharti`
- ✅ Is Superuser: Yes
- ✅ Is Active: Yes
- ✅ Email: bharti@gmail.com

If you still can't log in, try resetting the password using:
```bash
python reset_admin_password.py
```

