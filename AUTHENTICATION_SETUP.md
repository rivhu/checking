# Admin Dashboard Authentication Setup

## Changes Implemented

### 1. Backend (Django)

#### Views (`App/views.py`)

- Added `register` endpoint: Creates new admin account with password
- Added `login` endpoint: Authenticates user and returns auth token
- Added `logout` endpoint: Invalidates user token
- Added permission checks to all ViewSets:
  - `list` and `retrieve`: Anonymous users can view
  - `create`, `update`, `delete`: Only authenticated users can perform

#### URLs (`App/urls.py`)

- Added `/api/register/` - Register new admin
- Added `/api/login/` - Login admin
- Added `/api/logout/` - Logout admin

#### Settings (`settings.py`)

- Added `rest_framework.authtoken` to INSTALLED_APPS
- Configured Django REST Framework with:
  - Token authentication
  - Default permission class set to IsAuthenticated

### 2. Frontend

#### HTML (`admin_dashboard.html`)

- Added Authentication Modal with:
  - Login tab (username + password)
  - Register tab (username + password + confirm)
- Added "Login" button in navbar (toggles to "Logout" when authenticated)

#### JavaScript (`admin.js`)

- Authentication Management:
  - Stores auth token in browser localStorage
  - Checks authentication status on page load
  - Manages login/logout state
- New Functions:
  - `setAuthToken()` - Stores auth token and updates UI
  - `clearAuthToken()` - Removes auth token and updates UI
  - `submitLogin()` - Handles login form submission
  - `submitRegister()` - Handles registration form submission
  - `performLogout()` - Logs out authenticated user
  - `checkEditDeletePermission()` - Ensures user is authenticated before edits/deletes
- Security Enhancements:
  - Authorization token sent with all edit/delete API requests
  - Edit/Delete buttons check authentication first
  - Unauthenticated users directed to login modal

#### CSS (`admin.css`)

- Added styling for:
  - Auth modal and tabs
  - Auth button in navbar
  - Form inputs and animations

## Setup Instructions

### 1. Run Django Migrations

```bash
cd c:\Users\Rivhu Shil\OneDrive\Desktop\website
python manage.py migrate
```

This creates the Token table needed for authentication.

### 2. Restart Django Server

```bash
python manage.py runserver
```

### 3. Test Authentication

**To Register:**

1. Go to Admin Dashboard
2. Click "Login" button in navbar
3. Click "Register" tab
4. Enter username and password
5. Click "Register"

**To Login:**

1. Click "Login" button
2. Enter credentials
3. Click "Login"

**To Edit/Delete:**

- Only logged-in admins can edit or delete medicines, doctors, and appointments
- Unauthenticated users see error message and login prompt

## Security Features

✅ Password-protected admin access
✅ Token-based authentication
✅ Separate permissions for read vs write operations
✅ Token stored securely in localStorage
✅ Logout clears authentication
✅ API validates token on each request

## Testing Endpoints

- Register: `POST /api/register/` (body: {"username": "...", "password": "..."})
- Login: `POST /api/login/` (body: {"username": "...", "password": "..."})
- Logout: `POST /api/logout/` (requires token header)
- Edit Medicine: `PUT /api/medicines/{id}/` (requires token header)
- Delete Medicine: `DELETE /api/medicines/{id}/` (requires token header)
