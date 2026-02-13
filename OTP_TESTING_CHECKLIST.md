# OTP Testing Checklist

## Pre-Test Requirements

- [ ] Django migrations completed: `python manage.py makemigrations && python manage.py migrate`
- [ ] Django server running: `python manage.py runserver`
- [ ] Browser cache cleared (Ctrl+Shift+Delete)
- [ ] You have access to Django console/terminal to see OTP codes

---

## Quick Test Summary

| Test             | Steps                               | Expected Result                            | Pass |
| ---------------- | ----------------------------------- | ------------------------------------------ | ---- |
| Send OTP         | Enter phone, click "Send OTP"       | Green notification, OTP section visible    | \_   |
| Verify OTP       | Enter OTP code, click "Verify"      | Green notification, appointment form shown | \_   |
| Book Appointment | Fill form, click "Confirm"          | Green notification with ID, redirect       | \_   |
| OTP Expiry       | Wait 10+ min, try to verify old OTP | Error: "OTP has expired"                   | \_   |
| Invalid OTP      | Send OTP, enter wrong code          | Error: "Invalid OTP"                       | \_   |
| Resend Cooldown  | Click send again immediately        | "Resend OTP (30s)" button disabled         | \_   |
| Phone Locked     | After OTP sent, can't change phone  | Phone input disabled                       | \_   |

---

## Detailed Tests

### Test 1: Send OTP

**Goal**: Verify OTP can be sent and section appears

1. Open `/book-appointment/` page
2. Enter phone number: `9876543210`
3. Click "Send OTP" button
4. **Check**:
   - [ ] Green notification appears: "OTP sent successfully!"
   - [ ] OTP section becomes visible below
   - [ ] Phone input field becomes disabled
   - [ ] "Send OTP" button disappears
   - [ ] Django console shows OTP code (e.g., `OTP CODE: 456789`)
5. **PASS** if all above occur

---

### Test 2: Verify OTP

**Goal**: Verify OTP code validation works

1. From Test 1, check Django console for OTP code (e.g., `456789`)
2. Enter this code in the OTP field
3. Click "Verify" button
4. **Check**:
   - [ ] Green notification: "Phone number verified successfully!"
   - [ ] OTP section disappears
   - [ ] Phone verification section hides
   - [ ] Step 2 "Appointment Details" form appears
   - [ ] Doctor dropdown is populated with names
5. **PASS** if all above occur

---

### Test 3: Load Doctors

**Goal**: Verify doctors load after verification

1. From Test 2 (after OTP verified)
2. Click doctor dropdown
3. **Check**:
   - [ ] Dropdown shows "-- Choose a Doctor --" option
   - [ ] At least 1 doctor is listed
   - [ ] Doctor names show with specialty (e.g., "Dr. John (Cardiology)")
4. **PASS** if doctors appear

---

### Test 4: Complete Appointment Booking

**Goal**: Verify appointment is created with phone number

1. From Test 3, continue with form:
   - Select a doctor from dropdown
   - Enter name: `Test User`
   - Click on date field, select a future date/time
2. Click "Confirm Appointment" button
3. **Check**:
   - [ ] Button shows "Booking..."
   - [ ] Green notification appears with Appointment ID (long UUID)
   - [ ] Example: `Your Appointment ID: a1b2c3d4-e5f6-7890-abcd-ef1234567890`
   - [ ] Page redirects to home after ~3 seconds
4. **PASS** if appointment is created

---

### Test 5: Invalid OTP

**Goal**: Verify system rejects wrong OTP

1. Open `/book-appointment/` page
2. Enter phone number: `9876543211` (different from Test 1)
3. Click "Send OTP"
4. Check console, note OTP code (e.g., `123456`)
5. Enter WRONG code: `000000`
6. Click "Verify"
7. **Check**:
   - [ ] Red notification: "Invalid OTP"
   - [ ] Stay on same page
   - [ ] Can try again with correct code
8. **PASS** if error shown

---

### Test 6: OTP Expiry

**Goal**: Verify OTP expires after 10 minutes

1. Open `/book-appointment/` page
2. Enter phone number: `9876543212`
3. Click "Send OTP"
4. Note the expiry timer says "Expires in: 10:00"
5. **Option A - Manual Test:**
   - Wait ~30 seconds
   - Check timer counts down (9:30, 9:29, etc.)
   - Confirm countdown works
6. **Option B - Automated Test:**
   - Check database directly: `SELECT expires_at FROM app_otp WHERE phone_number='9876543212'`
   - Verify it's 10 minutes from now
7. **PASS** if timer counts down correctly

---

### Test 7: Resend Cooldown

**Goal**: Verify resend button has 30-second cooldown

1. Open `/book-appointment/` page
2. Enter phone number: `9876543213`
3. Click "Send OTP"
4. Check "Resend OTP" button after OTP section appears
5. **Check**:
   - [ ] Button shows "Resend OTP (30s)"
   - [ ] Button is disabled (grayed out)
   - [ ] Timer counts down: 29s, 28s, etc.
   - [ ] After 30 seconds, button becomes clickable
   - [ ] Button text changes to "Resend OTP"
6. **PASS** if timer works correctly

---

### Test 8: Phone Number Locked

**Goal**: Verify phone input is locked after OTP sent

1. Open `/book-appointment/` page
2. Enter phone number: `9876543214`
3. Before clicking "Send OTP", note the field is enabled
4. Click "Send OTP"
5. **Check**:
   - [ ] Phone input field becomes grayed out/disabled
   - [ ] Cannot edit phone number anymore
   - [ ] Must verify OTP to proceed
6. **PASS** if field becomes locked

---

### Test 9: Multiple Phone Numbers

**Goal**: Verify system handles different phone numbers

1. Test 1: Send OTP to phone `9876543215`, verify with it
2. Test 2: Open new browser tab/window
3. Test 3: Send OTP to phone `9876543216`
4. Check that each phone has separate OTP in database
5. **Check**:
   - [ ] Each phone gets unique OTP
   - [ ] OTPs don't conflict
   - [ ] Can verify each separately
6. **PASS** if independent

---

### Test 10: Database Verification

**Goal**: Verify appointment is stored in database with phone

**Using Django Shell:**

```bash
python manage.py shell
```

Then run:

```python
from App.models import Appointment

# View all appointments
for apt in Appointment.objects.all():
    print(f"ID: {apt.id}")
    print(f"Phone: {apt.phone_number}")
    print(f"Name: {apt.customer_name}")
    print(f"Doctor: {apt.doctor}")
    print(f"Verified: {apt.is_verified}")
    print("---")
```

**Expected Output:**

```
ID: a1b2c3d4-e5f6-7890-abcd-ef1234567890
Phone: 9876543210
Name: Test User
Doctor: Dr. John (Cardiology)
Verified: True
---
```

**PASS** if:

- [ ] Phone number is stored
- [ ] ID is UUID (not sequential number)
- [ ] is_verified is True
- [ ] All fields have expected values

---

## Summary Results

Count results:

- **Perfect**: All tests pass → ✅ Ready for production
- **9 pass**: One minor issue → ⚠️ Investigate
- **7-8 pass**: Several issues → ⚠️ Review setup
- **<7 pass**: Major issues → ❌ Re-run migrations

---

## Common Issues & Fixes

### OTP section doesn't appear

**Check**:

- Is Django server running?
- Did "Send OTP" button show success message?
- Open browser console (F12) for errors
- Try hard refresh (Ctrl+Shift+R)

### Can't see OTP code

**Check**:

- Look in Django terminal window (not browser console)
- Look for box with `==== OTP SENT TO: ====`
- The 6-digit code is printed inside

### "Phone number not verified" error

**Check**:

- Did you actually verify the OTP?
- Check that OTP wasn't expired (10 minutes max)
- Verify button showed success message?

### Appointment form doesn't appear

**Check**:

- Phone verification section should disappear first
- Check browser console for JavaScript errors
- Try refreshing page

### Doctor dropdown is empty

**Check**:

- Are doctors added to database?
- Run in Django shell: `from App.models import Doctor; print(Doctor.objects.all())`
- Add test doctors first if needed

---

## Test Data Setup

If you need test doctors first, run this in Django shell:

```python
from App.models import Doctor

Doctor.objects.create(
    name="Rajesh Kumar",
    specialty="Cardiology",
    is_available=True
)

Doctor.objects.create(
    name="Priya Singh",
    specialty="Dermatology",
    is_available=True
)

Doctor.objects.create(
    name="Amit Patel",
    specialty="Orthopedics",
    is_available=True
)

print("Doctors created successfully!")
```

---

## Migration Verification

Before testing, verify migrations ran:

```bash
python manage.py showmigrations App
```

**Should show:**

```
[X] 0001_initial
[X] 0002_otp_and_appointment_updates
```

If not, run:

```bash
python manage.py migrate
```

---

## Test Completion Checklist

- [ ] All 10 tests completed
- [ ] Noted number of tests passed
- [ ] No critical errors found
- [ ] Ready to demo to stakeholders
- [ ] Ready for production deployment
