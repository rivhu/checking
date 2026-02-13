# Quick Testing Guide

## Pre-Test Checklist

- [ ] Django server is running (`python manage.py runserver`)
- [ ] Database migrations completed (`python manage.py migrate`)
- [ ] Browser cache cleared
- [ ] You're accessing the admin dashboard

---

## Test 1: Check Authentication Required (Unauthenticated User)

**What to test**: Non-logged-in users should see auth requirement

1. Open admin dashboard
2. **Expected**: See yellow box saying "Authentication Required"
3. **Expected**: Navbar shows "Login" button (green)
4. **Expected**: No medicines/doctors/appointments tabs visible

✅ **PASS** if all above occur
❌ **FAIL** if tabs are visible

---

## Test 2: Registration Flow

**What to test**: New admin can register account

1. Click "Login" button (green navbar button)
2. Click "Register" tab
3. Enter:
   - Username: `testedmin`
   - Password: `TestPass123`
   - Confirm: `TestPass123`
4. Click "Register" button
5. **Expected**: Green notification "Account created and logged in successfully!"
6. **Expected**: Login modal closes
7. **Expected**: Navbar button changes to "Logout"
8. **Expected**: Admin content now visible with all tabs
9. **Expected**: Medicines tab loads data

✅ **PASS** if all above occur
❌ **FAIL** if notification shows error

---

## Test 3: Login Flow (with existing account)

**What to test**: Existing admin can login

1. Click "Logout" button (if currently logged in)
2. Confirm logged out (navbar shows "Login" again)
3. Click "Login" button
4. Enter:
   - Username: `testedmin`
   - Password: `TestPass123`
5. Click "Login" button
6. **Expected**: Green notification "Logged in successfully!"
7. **Expected**: Admin content visible
8. **Expected**: Can see medicines/doctors/appointments

✅ **PASS** if all notifications and content appear
❌ **FAIL** if "Invalid credentials" error shown

---

## Test 4: Unauthorized Edit Without Login

**What to test**: Non-logged-in users cannot edit

1. Logout (if logged in)
2. Try accessing admin dashboard directly via URL
3. You should see "Authentication Required" message
4. (If somehow tabs are visible) Try clicking "Edit" button on any item
5. **Expected**: Red error notification "You must login to edit or delete items"
6. **Expected**: Login modal appears automatically

✅ **PASS** if login modal appears and error shown
❌ **FAIL** if edit proceeds without login

---

## Test 5: Authorized Edit with Login

**What to test**: Logged-in admins CAN edit

1. Register/Login with account
2. Click "Medicines" tab
3. Find any medicine card
4. Click "Edit" button
5. **Expected**: Modal opens with form
6. Change the medicine name (add "EDITED" to it)
7. Click "Save Changes"
8. **Expected**: Green notification "Item updated successfully!"
9. **Expected**: Modified item appears in list with new name

✅ **PASS** if medicine is successfully updated
❌ **FAIL** if "Unauthorized" error appears

---

## Test 6: Delete Permission Check

**What to test**: Logged-in admins can delete

1. Ensure you're logged in
2. Click "Medicines" tab
3. Click "Delete" on any medicine
4. **Expected**: Confirmation modal appears
5. Click "Delete" in confirmation
6. **Expected**: Green notification "Item deleted successfully!"
7. **Expected**: Item removed from list

✅ **PASS** if deletion succeeds
❌ **FAIL** if authorization error shown

---

## Test 7: Login Persistence

**What to test**: Token persists across page reloads

1. Login with account
2. Refresh page (F5)
3. **Expected**: Still logged in (navbar shows "Logout")
4. **Expected**: Admin content still visible

✅ **PASS** if still authenticated after refresh
❌ **FAIL** if back to login screen

---

## Test 8: Logout Functionality

**What to test**: Logout clears authentication

1. While logged in, click "Logout" button
2. **Expected**: Green notification appears
3. **Expected**: Page reloads
4. **Expected**: "Authentication Required" message visible
5. **Expected**: Navbar shows "Login" button
6. **Expected**: Admin content hidden

✅ **PASS** if all above occur
❌ **FAIL** if still logged in after logout

---

## Test 9: Invalid Login Attempt

**What to test**: Wrong credentials rejected

1. Logout (if logged in)
2. Click "Login"
3. Enter:
   - Username: `testedmin`
   - Password: `WrongPassword`
4. Click "Login"
5. **Expected**: Red error notification "Invalid username or password"
6. **Expected**: Modal stays open (can retry)
7. **Expected**: Still not logged in

✅ **PASS** if error shown and access denied
❌ **FAIL** if login succeeds with wrong password

---

## Test 10: Cross-Tab Authentication

**What to test**: Token works across browser tabs

1. Login in Tab 1
2. Open admin dashboard in Tab 2
3. **Expected**: Tab 2 shows you're logged in
4. Logout in Tab 1
5. Go back to Tab 2
6. Refresh (F5)
7. **Expected**: Tab 2 now shows "Authentication Required"

✅ **PASS** if auth state synchronized
❌ **FAIL** if Tab 2 unchanged

---

## Test 11: Doctors Tab Edit (verify works for all item types)

**What to test**: Authentication works for all item types

1. Login
2. Click "Doctors" tab
3. Click "Edit" on any doctor
4. Change specialty field
5. Click "Save Changes"
6. **Expected**: Green notification and updated list

✅ **PASS** if doctors can be edited
❌ **FAIL** if error shown

---

## Test 12: Appointments Tab Edit

**What to test**: Appointments also require auth

1. Login
2. Click "Appointments" tab
3. Click "Edit" on any appointment
4. Change customer name
5. Click "Save Changes"
6. **Expected**: Successfully updated

✅ **PASS** if appointments can be edited
❌ **FAIL** if error or not authenticated

---

## Common Issues & Fixes

### Issue: "Username already exists" on registration
**Fix**: Username already registered. Use different username.

### Issue: Green Login button not clickable
**Fix**: Try hard refresh (Ctrl+Shift+R) to clear cache

### Issue: Still can't edit after login
**Fix**: 
1. Open browser DevTools (F12)
2. Go to Application → Local Storage
3. Check that `adminAuthToken` exists
4. If not, try logging in again

### Issue: Migrations error
**Fix**: Run this command:
```bash
python manage.py migrate auth
python manage.py migrate rest_framework
python manage.py migrate
```

### Issue: Token table doesn't exist
**Fix**: Make sure migrations ran:
```bash
python manage.py migrate
```

---

## Test Results Summary

Fill in after testing:

| Test | Expected | Result | Pass/Fail |
|------|----------|--------|-----------|
| 1. Auth Required | Yellow message | ______ | _____ |
| 2. Registration | Account created | ______ | _____ |
| 3. Login | Logged in with token | ______ | _____ |
| 4. Unauth Edit | Error + Login modal | ______ | _____ |
| 5. Auth Edit | Item edited | ______ | _____ |
| 6. Delete | Item deleted | ______ | _____ |
| 7. Persistence | Still logged after refresh | ______ | _____ |
| 8. Logout | Logged out | ______ | _____ |
| 9. Invalid Login | Error shown | ______ | _____ |
| 10. Cross-Tab | Synced state | ______ | _____ |
| 11. Doctors Edit | Successfully edited | ______ | _____ |
| 12. Appointments Edit | Successfully edited | ______ | _____ |

---

## Success Criteria

✅ All 12 tests passing = Authentication fully implemented and working!
⚠️ 10-11 tests passing = Minor issues to fix
❌ Less than 10 passing = Run migrations and clear cache, then retry
