# OTP Verification for Appointments - Setup Guide

## ✅ Implementation Complete

Your appointment booking system now includes OTP verification with phone number storage and unique appointment IDs!

---

## What Changed

### Backend Changes

#### 1. **models.py** - Added Two New Models

```python
✅ OTP Model - Stores temporary OTP records
   - phone_number: The user's phone number
   - otp_code: 6-digit random code
   - is_verified: Boolean flag
   - created_at: Timestamp
   - expires_at: 10-minute expiry time

✅ Updated Appointment Model
   - Added phone_number field
   - Added is_verified field
   - Changed id to UUID (unique identifier instead of sequential)
   - Added created_at timestamp
```

#### 2. **serializers.py** - Added OTP Serializer

```python
✅ OTPSerializer - For OTP data handling
```

#### 3. **views.py** - Added 3 New OTP Endpoints

```python
✅ POST /api/send-otp/
   - Sends 6-digit OTP to phone number
   - OTP valid for 10 minutes
   - Deletes previous OTPs for same number
   - Returns: otp_for_testing (for development only)

✅ POST /api/verify-otp/
   - Verifies OTP code against phone number
   - Checks if not expired
   - Marks OTP as verified
   - Returns: success message

✅ POST /api/create-appointment/
   - Creates appointment ONLY after OTP verification
   - Validates doctor exists
   - Stores verified phone number
   - Returns: appointment with unique UUID ID
```

#### 4. **urls.py** - Added OTP Routes

```python
/api/send-otp/
/api/verify-otp/
/api/create-appointment/
```

### Frontend Changes

#### 1. **book_appointment.html** - Complete Redesign

**Two-Step Process:**

**Step 1: Phone Verification**

- Phone number input field (10+ digits)
- "Send OTP" button
- OTP input field (6 digits)
- "Verify" button
- Resend timer (30 seconds)
- OTP expiry timer (10 minutes)
- Real-time notifications

**Step 2: Appointment Details** (visible only after OTP verification)

- Doctor selection dropdown
- Customer name input
- Appointment date/time picker
- Confirm appointment button

#### 2. **Features**

- 30-second resend cooldown
- 10-minute OTP expiry
- Real-time countdown timers
- Input validation
- Success/error notifications
- Doctor list dynamically loaded
- Phone number locked after OTP sent

---

## Database Schema

### OTP Table

```
id          | primary key
phone_number| CharField(20)
otp_code    | CharField(6)
is_verified | Boolean
created_at  | DateTime
expires_at  | DateTime
```

### Appointment Table (Modified)

```
id              | UUIDField (primary key) - CHANGED!
doctor_id       | ForeignKey
customer_name   | CharField(100)
phone_number    | CharField(20) - NEW!
date            | DateTime
is_verified     | Boolean - NEW!
created_at      | DateTime - NEW!
```

---

## Setup Steps

### Step 1: Run Migrations

```bash
cd c:\Users\Rivhu Shil\OneDrive\Desktop\website
python manage.py makemigrations
python manage.py migrate
```

**What happens:**

- Creates `app_otp` table
- Modifies `app_appointment` table to add:
  - `phone_number` field
  - `is_verified` field
  - `created_at` field
  - Changes `id` from Integer to UUID

### Step 2: Restart Django Server

```bash
python manage.py runserver
```

### Step 3: Test OTP Flow

#### Test Scenario 1: Send OTP

1. Go to `/book-appointment/` page
2. Enter phone number: `9876543210`
3. Click "Send OTP"
4. **Expected**:
   - Green notification "OTP sent successfully!"
   - OTP section appears
   - Check Django console/log for OTP code
   - OTP input field visible

#### Test Scenario 2: Verify OTP

1. Check the console for OTP code (e.g., `123456`)
2. Enter OTP in the field
3. Click "Verify" button
4. **Expected**:
   - Green notification "Phone number verified successfully!"
   - Step 2 form appears with doctor selection
   - Phone verification section hidden

#### Test Scenario 3: Book Appointment

1. After OTP verified, fill in:
   - Doctor: Select from dropdown
   - Name: Enter any name
   - Date/Time: Select future date/time
2. Click "Confirm Appointment"
3. **Expected**:
   - Green notification showing Appointment ID (UUID)
   - Redirects to home page after 3 seconds

#### Test Scenario 4: OTP Expiry

1. Enter phone number and send OTP
2. Wait 10 minutes without verifying
3. Try to verify the OTP
4. **Expected**: Error message "OTP has expired"

#### Test Scenario 5: Invalid OTP

1. Send OTP to phone number
2. Enter wrong OTP code (e.g., `000000`)
3. Click "Verify"
4. **Expected**: Error message "Invalid OTP"

---

## API Endpoints

### Send OTP

```
POST /api/send-otp/
Content-Type: application/json

Request:
{
    "phone_number": "9876543210"
}

Response (200):
{
    "message": "OTP sent to 9876543210",
    "phone_number": "9876543210",
    "otp_for_testing": "123456"  ← Remove in production!
}

Response (400):
{
    "error": "Invalid phone number format"
}
```

### Verify OTP

```
POST /api/verify-otp/
Content-Type: application/json

Request:
{
    "phone_number": "9876543210",
    "otp_code": "123456"
}

Response (200):
{
    "message": "OTP verified successfully",
    "phone_number": "9876543210",
    "is_verified": true
}

Response (400):
{
    "error": "Invalid OTP" | "OTP has expired"
}
```

### Create Appointment

```
POST /api/create-appointment/
Content-Type: application/json

Request:
{
    "phone_number": "9876543210",
    "customer_name": "John Doe",
    "doctor": 1,
    "date": "2026-02-20T14:30:00"
}

Response (201):
{
    "message": "Appointment booked successfully",
    "appointment": {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "doctor": 1,
        "customer_name": "John Doe",
        "phone_number": "9876543210",
        "date": "2026-02-20T14:30:00Z",
        "is_verified": true,
        "created_at": "2026-02-13T10:00:00Z"
    }
}

Response (400):
{
    "error": "Phone number not verified. Please verify OTP first."
}
```

---

## Database Query Examples

### View All Appointments with Phone Numbers

```sql
SELECT id, customer_name, phone_number, date, is_verified
FROM app_appointment
ORDER BY created_at DESC;
```

### View All Verified OTPs

```sql
SELECT phone_number, is_verified, created_at
FROM app_otp
WHERE is_verified = true;
```

### Find Appointments by Phone Number

```sql
SELECT * FROM app_appointment
WHERE phone_number = '9876543210';
```

---

## Console Output Example

When OTP is sent, you'll see in Django console:

```
==================================================
OTP SENT TO: 9876543210
OTP CODE: 456789
==================================================
```

---

## Production Considerations

### For Real SMS Integration (Twilio Example)

Replace the `send_otp_to_phone()` function in `views.py`:

```python
from twilio.rest import Client

def send_otp_to_phone(phone_number, otp_code):
    # Initialize Twilio client with your credentials
    account_sid = "your_account_sid"
    auth_token = "your_auth_token"
    client = Client(account_sid, auth_token)

    message = client.messages.create(
        body=f"Your OTP for appointment booking is: {otp_code}",
        from_="+1234567890",  # Your Twilio phone number
        to=f"+91{phone_number}"  # Indian format example
    )

    return message.sid is not None
```

### Important Production Changes:

1. **Remove `otp_for_testing`** from response
2. **Use strong OTP service** (Twilio, AWS SNS, etc.)
3. **Set ALLOWED_HOSTS** in settings.py
4. **Enable HTTPS** for secure transmission
5. **Change SECRET_KEY** in settings.py
6. **Set DEBUG = False** in settings.py
7. **Add CSRF protection** for frontend forms

---

## Troubleshooting

### Issue: "Module not found" error on migration

**Solution**: Make sure all imports are correct. Run:

```bash
python manage.py makemigrations App
python manage.py migrate
```

### Issue: OTP section not showing after send

**Solution**: Check browser console (F12) for JavaScript errors

### Issue: Appointment ID is showing as UUID instead of number

**Solution**: This is expected! UUID is now the primary key for more security.

### Issue: "Phone number not verified" error when creating appointment

**Solution**: Make sure you:

1. Sent OTP
2. Entered correct OTP
3. Successfully verified
4. Verify immediately (check if OTP is expired)

### Issue: Can't see OTP in console

**Solution**:

- Check Django server terminal window (not browser console)
- Look for lines with `==== OTP SENT TO: ====`
- The 6-digit code is printed just before and after

---

## Files Modified

1. ✅ `/App/models.py` - Added OTP model, updated Appointment
2. ✅ `/App/serializers.py` - Added OTPSerializer
3. ✅ `/App/views.py` - Added send_otp, verify_otp, create_appointment endpoints
4. ✅ `/App/urls.py` - Added OTP routes
5. ✅ `/templates/book_appointment.html` - Complete redesign with OTP flow

---

## Next Steps

1. Run migrations
2. Restart Django
3. Test the OTP flow
4. In production, integrate real SMS service (Twilio, etc.)
5. Remove `otp_for_testing` from API response

You're all set! 🎉
