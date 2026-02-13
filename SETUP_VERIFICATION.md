# Setup Verification Checklist

## Before Running Your Application

### ✅ Backend Setup

- [x] **views.py** - Authentication endpoints added
  - Register endpoint: `POST /api/register/`
  - Login endpoint: `POST /api/login/`
  - Logout endpoint: `POST /api/logout/`
  - ViewSet permissions configured

- [x] **urls.py** - Routes registered
  - Auth endpoints properly mapped
  - All routes prefixed with `/api/`

- [x] **settings.py** - Configuration complete
  - `rest_framework.authtoken` added to INSTALLED_APPS
  - REST_FRAMEWORK settings configured
  - TokenAuthentication enabled

### ✅ Frontend Setup

- [x] **admin_dashboard.html** - UI elements added
  - Login button in navbar
  - Auth modal with login/register tabs
  - Admin content visibility toggle
  - Auth required notice

- [x] **admin.js** - Functionality complete
  - Authentication state management
  - Login/register/logout handlers
  - Permission checks for edit/delete
  - Token included in API requests
  - Auto-logout on token expiry

- [x] **admin.css** - Styling applied
  - Auth modal styling
  - Form styling
  - Button styling
  - Responsive design

---

## Installation Steps (REQUIRED)

### Step 1: Database Migration

```bash
# Navigate to project
cd c:\Users\Rivhu Shil\OneDrive\Desktop\website

# Run migrations to create token table
python manage.py migrate
```

**What this does**: Creates `authtoken_token` table in database for storing authentication tokens

**Expected output**:

```
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying auth.0001_initial... OK
  ...
  Applying authtoken.0001_initial... OK
  ...
```

### Step 2: Start Django Server

```bash
python manage.py runserver
```

**Expected output**:

```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

### Step 3: Access Admin Dashboard

Navigate to: `http://localhost:8000/admin-dashboard/`

**Expected**: You should see "Authentication Required" message

---

## Post-Installation Verification

### ✅ Can you see this?

1. **Navigation bar with green "Login" button** ✓
2. **Yellow "Authentication Required" notice** ✓
3. **No admin tabs (Medicines, Doctors, Appointments) visible** ✓

### ✅ Can you do this?

1. **Click "Login" button** → Auth modal opens ✓
2. **See "Register" and "Login" tabs** → Both tabs visible ✓
3. **Fill registration form and register** → Account created ✓
4. **Admin tabs appear** → Content now visible ✓
5. **Edit a medicine** → Modal opens, edit works ✓
6. **Delete a medicine** → Confirmation modal works ✓
7. **Logout** → Back to login screen ✓
8. **Login again** → Access restored ✓

---

## Troubleshooting

### Problem: "No such table: authtoken_token"

**Solution**:

```bash
python manage.py migrate
```

Then restart server.

### Problem: "ModuleNotFoundError: No module named 'rest_framework'"

**Solution**:

```bash
pip install djangorestframework
```

Then restart server.

### Problem: Auth modal not showing

**Solution**:

- Hard refresh browser: `Ctrl+Shift+R`
- Check browser console (F12) for errors
- Clear localStorage: `localStorage.clear()` in console

### Problem: Medicine tabs show but can't edit

**Solution**:

- Try reloading page
- Check browser console for token errors
- Logout and login again

### Problem: "405 Method Not Allowed" on edit/delete

**Solution**:

- Make sure you're logged in first
- Check that token is stored: Look in Dev Tools → Application → Local Storage → "adminAuthToken"

---

## Database Changes

A new table was created by migrations:

- **Table**: `authtoken_token`
- **Columns**: id, key (token), user_id, created
- **Purpose**: Stores auth tokens for each admin

---

## Files Configuration Summary

### Django Settings Applied

```python
INSTALLED_APPS:
- rest_framework ✓
- rest_framework.authtoken ✓

REST_FRAMEWORK:
- DEFAULT_AUTHENTICATION_CLASSES = TokenAuthentication ✓
- DEFAULT_PERMISSION_CLASSES = IsAuthenticated ✓
```

### API Permissions Applied

```python
ViewSets (Medicine, Doctor, Appointment):
- LIST & RETRIEVE: AllowAny() - Public ✓
- CREATE, UPDATE, DELETE: IsAuthenticated() - Admin only ✓
```

---

## Next Steps

1. ✅ Run migrations
2. ✅ Start Django server
3. ✅ Test registration (create first admin account)
4. ✅ Test login/logout
5. ✅ Test edit/delete operations
6. ✅ Verify all functionality works

---

## Support Documentation Created

Three helper documents have been created:

1. **AUTHENTICATION_SETUP.md** - Technical setup guide
2. **IMPLEMENTATION_COMPLETE.md** - Detailed implementation summary
3. **TESTING_GUIDE.md** - Step-by-step testing procedures

---

## Security Notes

⚠️ **Important for Production**:

1. **Change SECRET_KEY**
   - Currently shows: `django-insecure-...`
   - Location: `settings.py`
   - Generate new: `python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'`

2. **Enable HTTPS**
   - Required for secure token transmission
   - Use during production deployment

3. **Set DEBUG = False**
   - Change in `settings.py` for production

4. **Use Strong Passwords**
   - Enforce minimum length
   - Consider password validator

---

## Ready to Test?

Once migrations complete and server is running:

1. Open: `http://localhost:8000/admin-dashboard/`
2. Click "Login" → Click "Register"
3. Create account with username and password
4. Try editing/deleting items
5. Verify functionality

**That's it! Your admin dashboard is now password-protected!** 🔒
