# Multi-School Management System - API Endpoints

**Base URL:** `http://127.0.0.1:8000/api/v1/school/`

**Authentication:** JWT Bearer Token (except registration and login)

---redeployment

## 📑 Table of Contents
- [Authentication APIs](#authentication-apis)
- [Dashboard APIs](#dashboard-apis)
- [Schools Management APIs](#schools-management-apis)
- [ClassRoom Management APIs](#classroom-management-apis)
- [Student Management APIs](#student-management-apis)
- [Staff Management APIs](#staff-management-apis)
- [FeeRecord Management APIs](#feerecord-management-apis)
- [SalaryRecord Management APIs](#salaryrecord-management-apis)
- [Response Codes](#response-codes)
- [Error Handling](#error-handling)

---

## 🔐 Authentication APIs

### 1. Register School
**Endpoint:** `POST /auth/register-school/`

**Description:** Register a new school with school_admin user. School starts as inactive (no trial period).

**Auth Required:** No

**Request Body:**
```json
{
  "school_name": "Green Valley School",
  "school_mobile": "9876543210",
  "username": "greenvalley_admin",
  "email": "admin@greenvalley.com",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Success Response (201 Created):**
```json
{
  "message": "School registered successfully. Your subscription is inactive. Please contact the administrator.",
  "user": {
    "id": 1,
    "username": "greenvalley_admin",
    "email": "admin@greenvalley.com",
    "role": "school_admin"
  },
  "school": {
    "id": 1,
    "name": "Green Valley School",
    "active": false,
    "subscription_active": false
  },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "school_name": ["A school with this name already exists."],
  "username": ["A user with this username already exists."],
  "password_confirm": ["Passwords do not match."]
}
```

---

### 2. Login
**Endpoint:** `POST /auth/login/`

**Description:** Login for all user types (superuser, school_admin, staff, student). Returns JWT tokens and role-based user data.

**Auth Required:** No

**Request Body:**
```json
{
  "username": "greenvalley_admin",
  "password": "SecurePass123!"
}
```

**Success Response - School Admin (200 OK):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 1,
    "username": "greenvalley_admin",
    "email": "admin@greenvalley.com",
    "first_name": "John",
    "last_name": "Doe",
    "role": "school_admin"
  },
  "school": {
    "id": 1,
    "name": "Green Valley School",
    "active": true,
    "subscription_active": true,
    "subscription_end": "2025-12-31"
  },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

**Success Response - Staff (200 OK):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 5,
    "username": "staff_john",
    "email": "john@greenvalley.com",
    "first_name": "John",
    "last_name": "Smith",
    "role": "staff"
  },
  "school": {
    "id": 1,
    "name": "Green Valley School",
    "active": true,
    "subscription_active": true,
    "subscription_end": "2025-12-31"
  },
  "staff_id": 3,
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

**Success Response - Student (200 OK):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 10,
    "username": "student_jane",
    "email": "jane@greenvalley.com",
    "first_name": "Jane",
    "last_name": "Doe",
    "role": "student"
  },
  "school": {
    "id": 1,
    "name": "Green Valley School",
    "active": true,
    "subscription_active": true,
    "subscription_end": "2025-12-31"
  },
  "student_id": 8,
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

**Success Response - Superuser (200 OK):**
```json
{
  "message": "Login successful",
  "user": {
    "id": 1,
    "username": "superadmin",
    "email": "super@admin.com",
    "first_name": "Super",
    "last_name": "Admin",
    "role": "superuser"
  },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "non_field_errors": ["Invalid username or password."]
}
```

**Error Response - Subscription Expired (400 Bad Request):**
```json
{
  "non_field_errors": ["Your school subscription has expired. Please contact the administrator."]
}
```

**Error Response - Account Disabled (400 Bad Request):**
```json
{
  "non_field_errors": ["This account has been disabled."]
}
```

---

### 3. Logout
**Endpoint:** `POST /auth/logout/`

**Description:** Logout current user and blacklist refresh token.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Success Response (200 OK):**
```json
{
  "message": "Logged out successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Token is invalid or expired"
}
```

---

### 4. Refresh Token
**Endpoint:** `POST /auth/token/refresh/`

**Description:** Refresh access token using refresh token.

**Auth Required:** No (but requires valid refresh token)

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Success Response (200 OK):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Token is invalid or expired",
  "code": "token_not_valid"
}
```

---

### 5. User Profile
**Endpoint:** `GET /auth/profile/`

**Description:** Get current user profile with detailed information.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "username": "greenvalley_admin",
  "email": "admin@greenvalley.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "school_admin",
  "school_id": 1,
  "school_name": "Green Valley School",
  "subscription_active": true,
  "linked_staff_id": null,
  "linked_student_id": null,
  "is_active": true,
  "date_joined": "2025-11-01T10:30:00Z",
  "last_login": "2025-11-02T14:15:00Z"
}
```

---

## 📊 Dashboard APIs

### 1. Superuser Dashboard
**Endpoint:** `GET /dashboard/superuser/`

**Description:** Dashboard for superuser showing all schools and system statistics.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "role": "superuser",
  "statistics": {
    "total_schools": 15,
    "active_schools": 12,
    "inactive_schools": 3,
    "expired_schools": 2,
    "expiring_soon": 3,
    "total_revenue": 450000.00
  },
  "recent_schools": [
    {
      "id": 15,
      "name": "New School",
      "mobile": "9876543210",
      "subscription_start": "2025-11-01",
      "subscription_end": "2025-12-01",
      "active": true,
      "is_subscription_active": true,
      "days_until_expiry": 29,
      "payment_amount": "30000.00",
      "last_payment_date": "2025-11-01",
      "created_at": "2025-11-01T10:00:00Z"
    }
  ],
  "attention_required": [
    {
      "id": 3,
      "name": "Expired School",
      "active": false,
      "subscription_end": "2025-10-15",
      "is_subscription_active": false
    }
  ]
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "Only superusers can access this resource."
}
```

---

### 2. School Admin Dashboard
**Endpoint:** `GET /dashboard/school-admin/`

**Description:** Dashboard for school_admin showing their school statistics.

**Auth Required:** Yes (School Admin only, Active subscription required)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "role": "school_admin",
  "school": {
    "id": 1,
    "name": "Green Valley School",
    "subscription_active": true,
    "subscription_end": "2025-12-31",
    "days_until_expiry": 59
  },
  "statistics": {
    "students": {
      "total": 250,
      "active": 245,
      "inactive": 5
    },
    "staff": {
      "total": 30,
      "active": 28
    },
    "classrooms": {
      "total": 15
    },
    "fees_current_month": {
      "total": 500000.00,
      "paid": 450000.00,
      "pending": 50000.00
    },
    "salary_current_month": {
      "total": 420000.00,
      "paid_count": 25,
      "pending_count": 3
    },
    "attendance_today": {
      "present": 26,
      "absent": 2,
      "total_staff": 28
    }
  },
  "recent_students": [
    {
      "id": 251,
      "admission_no": "GV2025251",
      "first_name": "John",
      "last_name": "Doe",
      "created_at": "2025-11-02T10:00:00Z"
    }
  ]
}
```

**Error Response (403 Forbidden - Subscription Expired):**
```json
{
  "detail": "Your school subscription has expired. Please contact the administrator to renew."
}
```

---

### 3. Staff Dashboard
**Endpoint:** `GET /dashboard/staff/`

**Description:** Dashboard for staff showing their salary records and attendance.

**Auth Required:** Yes (Staff only, Active subscription required)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "role": "staff",
  "staff": {
    "id": 3,
    "name": "John Smith",
    "designation": "Math Teacher",
    "joining_date": "2020-06-01",
    "monthly_salary": 35000.00,
    "years_of_service": 5
  },
  "school": {
    "id": 1,
    "name": "Green Valley School"
  },
  "current_month_salary": {
    "id": 15,
    "net_salary": 38500.00,
    "paid": true
  },
  "salary_records": [
    {
      "id": 15,
      "month": 11,
      "year": 2025,
      "base_salary": "35000.00",
      "net_salary": "38500.00",
      "paid": true,
      "paid_on": "2025-11-01",
      "payment_mode": "bank_transfer"
    }
  ],
  "attendance_summary": {
    "total_days": 20,
    "present": 18,
    "absent": 0,
    "leave": 1,
    "half_day": 1,
    "overtime": 2
  },
  "recent_attendance": [
    {
      "id": 100,
      "date": "2025-11-02",
      "status": "present",
      "hours_worked": "8.00",
      "notes": ""
    }
  ]
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "No staff record linked to this account"
}
```

---

### 4. Student Dashboard
**Endpoint:** `GET /dashboard/student/`

**Description:** Dashboard for student showing their fee records and class information.

**Auth Required:** Yes (Student only, Active subscription required)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "role": "student",
  "student": {
    "id": 8,
    "admission_no": "GV2024008",
    "name": "Jane Doe",
    "class": "Class 10-A",
    "section": "A",
    "enrollment_status": "active"
  },
  "school": {
    "id": 1,
    "name": "Green Valley School"
  },
  "current_month_fee": {
    "id": 50,
    "total_amount": 5500.00,
    "paid": false
  },
  "total_pending_fees": 11000.00,
  "fee_records": [
    {
      "id": 50,
      "month": 11,
      "year": 2025,
      "total_amount": "5000.00",
      "late_fee": "500.00",
      "discount": "0.00",
      "paid": false,
      "paid_on": null,
      "payment_mode": "",
      "academic_year": "2025-2026"
    },
    {
      "id": 49,
      "month": 10,
      "year": 2025,
      "total_amount": "5000.00",
      "late_fee": "0.00",
      "discount": "0.00",
      "paid": true,
      "paid_on": "2025-10-05",
      "payment_mode": "online",
      "academic_year": "2025-2026"
    }
  ]
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "No student record linked to this account"
}
```

---

## 🏫 Schools Management APIs (Superuser Only)

### 1. List All Schools
**Endpoint:** `GET /schools/`

**Description:** Get paginated list of all schools with filtering, searching, and ordering.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number (default: 1)
- `page_size` (int): Items per page (default: 20, max: 100)
- `active` (boolean): Filter by active status (true/false)
- `search` (string): Search in name, mobile
- `ordering` (string): Order by field (name, created_at, subscription_end, payment_amount)
  - Prefix with `-` for descending order
  - Example: `-created_at` for newest first

**Example Requests:**
```
GET /schools/                          # All schools, page 1
GET /schools/?page=2&page_size=50      # Page 2, 50 items
GET /schools/?active=true              # Only active schools
GET /schools/?search=Green             # Search by name
GET /schools/?ordering=-subscription_end  # Order by expiry date
```

**Success Response (200 OK):**
```json
{
  "count": 25,
  "next": "http://127.0.0.1:8000/api/v1/school/schools/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Green Valley School",
      "mobile": "9876543210",
      "subscription_start": "2025-11-01",
      "subscription_end": "2025-12-01",
      "active": true,
      "payment_amount": "30000.00",
      "last_payment_date": "2025-11-01",
      "is_subscription_active": true,
      "days_until_expiry": 29,
      "created_at": "2025-10-01T10:00:00Z",
      "updated_at": "2025-11-01T12:00:00Z"
    }
  ]
}
```

---

### 2. Create School
**Endpoint:** `POST /schools/`

**Description:** Create a new school (starts as inactive).

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "name": "Sunrise Academy",
  "mobile": "9988776655",
  "subscription_start": null,
  "subscription_end": null,
  "active": false,
  "payment_amount": null,
  "last_payment_date": null
}
```

**Success Response (201 Created):**
```json
{
  "id": 26,
  "name": "Sunrise Academy",
  "mobile": "9988776655",
  "subscription_start": null,
  "subscription_end": null,
  "active": false,
  "payment_amount": null,
  "last_payment_date": null,
  "is_subscription_active": false,
  "days_until_expiry": null,
  "created_at": "2025-11-02T14:30:00Z",
  "updated_at": "2025-11-02T14:30:00Z"
}
```

**Error Response (400 Bad Request):**
```json
{
  "name": ["School with this name already exists."],
  "mobile": ["This field is required."]
}
```

---

### 3. Get School Details
**Endpoint:** `GET /schools/{id}/`

**Description:** Get detailed information about a specific school.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "name": "Green Valley School",
  "mobile": "9876543210",
  "subscription_start": "2025-11-01",
  "subscription_end": "2025-12-01",
  "active": true,
  "payment_amount": "30000.00",
  "last_payment_date": "2025-11-01",
  "is_subscription_active": true,
  "days_until_expiry": 29,
  "created_at": "2025-10-01T10:00:00Z",
  "updated_at": "2025-11-01T12:00:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### 4. Update School
**Endpoint:** `PUT /schools/{id}/`

**Description:** Full update of school details.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "name": "Green Valley School Updated",
  "mobile": "9876543210",
  "subscription_start": "2025-11-01",
  "subscription_end": "2025-12-01",
  "active": true,
  "payment_amount": "30000.00",
  "last_payment_date": "2025-11-01"
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "name": "Green Valley School Updated",
  "mobile": "9876543210",
  "subscription_start": "2025-11-01",
  "subscription_end": "2025-12-01",
  "active": true,
  "payment_amount": "30000.00",
  "last_payment_date": "2025-11-01",
  "is_subscription_active": true,
  "days_until_expiry": 29,
  "created_at": "2025-10-01T10:00:00Z",
  "updated_at": "2025-11-02T14:45:00Z"
}
```

---

### 5. Partial Update School
**Endpoint:** `PATCH /schools/{id}/`

**Description:** Partial update of school details (only send fields to update).

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "mobile": "9999999999",
  "active": false
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "name": "Green Valley School Updated",
  "mobile": "9999999999",
  "subscription_start": "2025-11-01",
  "subscription_end": "2025-12-01",
  "active": false,
  "payment_amount": "30000.00",
  "last_payment_date": "2025-11-01",
  "is_subscription_active": false,
  "days_until_expiry": 29,
  "created_at": "2025-10-01T10:00:00Z",
  "updated_at": "2025-11-02T14:50:00Z"
}
```

---

### 6. Delete School
**Endpoint:** `DELETE /schools/{id}/`

**Description:** Delete a school permanently.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (204 No Content):**
```
(Empty response body)
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### 7. Start/Renew Subscription
**Endpoint:** `POST /schools/{id}/start-subscription/`

**Description:** Activate or renew school subscription with start and end dates.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "subscription_start": "2025-11-01",
  "subscription_end": "2026-11-01",
  "payment_amount": 30000.00
}
```

**Field Descriptions:**
- `subscription_start` (date, required): Subscription start date (YYYY-MM-DD)
- `subscription_end` (date, required): Subscription end date (YYYY-MM-DD)
- `payment_amount` (decimal, optional): Amount paid by school

**Success Response (200 OK):**
```json
{
  "message": "Subscription activated for Green Valley School",
  "school": {
    "id": 1,
    "name": "Green Valley School",
    "mobile": "9876543210",
    "subscription_start": "2025-11-01",
    "subscription_end": "2026-11-01",
    "active": true,
    "payment_amount": "30000.00",
    "last_payment_date": "2025-11-02",
    "is_subscription_active": true,
    "days_until_expiry": 365,
    "created_at": "2025-10-01T10:00:00Z",
    "updated_at": "2025-11-02T15:00:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Both subscription_start and subscription_end are required"
}
```

---

### 8. End Subscription
**Endpoint:** `POST /schools/{id}/end-subscription/`

**Description:** Immediately deactivate school subscription.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:** (No body required)

**Success Response (200 OK):**
```json
{
  "message": "Subscription deactivated for Green Valley School",
  "school": {
    "id": 1,
    "name": "Green Valley School",
    "mobile": "9876543210",
    "subscription_start": "2025-11-02",
    "subscription_end": "2025-12-02",
    "active": false,
    "payment_amount": "30000.00",
    "last_payment_date": "2025-11-02",
    "is_subscription_active": false,
    "days_until_expiry": 30,
    "created_at": "2025-10-01T10:00:00Z",
    "updated_at": "2025-11-02T15:05:00Z"
  }
}
```

---

### 9. List Inactive Schools
**Endpoint:** `GET /schools/inactive/`

**Description:** Get paginated list of all inactive schools.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page

**Success Response (200 OK):**
```json
{
  "count": 5,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 3,
      "name": "Sunset School",
      "mobile": "9988776655",
      "subscription_start": "2025-09-01",
      "subscription_end": "2025-10-01",
      "active": false,
      "payment_amount": "25000.00",
      "last_payment_date": "2025-09-01",
      "is_subscription_active": false,
      "days_until_expiry": 0,
      "created_at": "2025-08-15T10:00:00Z",
      "updated_at": "2025-10-01T10:00:00Z"
    }
  ]
}
```

---

### 10. List Expiring Soon
**Endpoint:** `GET /schools/expiring-soon/`

**Description:** Get schools with subscriptions expiring within 7 days.

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page

**Success Response (200 OK):**
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 5,
      "name": "Morning Star School",
      "mobile": "9123456789",
      "subscription_start": "2025-10-10",
      "subscription_end": "2025-11-05",
      "active": true,
      "payment_amount": "28000.00",
      "last_payment_date": "2025-10-10",
      "is_subscription_active": true,
      "days_until_expiry": 3,
      "created_at": "2025-09-20T10:00:00Z",
      "updated_at": "2025-10-10T10:00:00Z"
    }
  ]
}
```

---

### 11. List Expired Schools
**Endpoint:** `GET /schools/expired/`

**Description:** Get all schools with expired subscriptions (past end date).

**Auth Required:** Yes (Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page

**Success Response (200 OK):**
```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 7,
      "name": "Riverside Academy",
      "mobile": "9887766554",
      "subscription_start": "2025-09-01",
      "subscription_end": "2025-10-15",
      "active": true,
      "payment_amount": "32000.00",
      "last_payment_date": "2025-09-01",
      "is_subscription_active": false,
      "days_until_expiry": 0,
      "created_at": "2025-08-25T10:00:00Z",
      "updated_at": "2025-09-01T10:00:00Z"
    }
  ]
}
```

---

## 🏫 ClassRoom Management APIs (School Admin)

### 1. List All ClassRooms
**Endpoint:** `GET /classrooms/`

**Description:** Get paginated list of school's classrooms with student count, filtering, and searching.

**Auth Required:** Yes (School Admin, Staff, Student for own school; Superuser for all)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number (default: 1)
- `page_size` (int): Items per page (default: 20, max: 100)
- `section` (string): Filter by section
- `search` (string): Search in name, section
- `ordering` (string): Order by field (name, section, created_at)
  - Prefix with `-` for descending order

**Example Requests:**
```
GET /classrooms/                       # All classrooms, page 1
GET /classrooms/?page=2&page_size=50   # Page 2, 50 items
GET /classrooms/?section=A             # Only section A
GET /classrooms/?search=Class 10       # Search by name
GET /classrooms/?ordering=name         # Order by name
```

**Success Response (200 OK):**
```json
{
  "count": 15,
  "next": "http://127.0.0.1:8000/api/v1/school/classrooms/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "name": "Class 10",
      "section": "A",
      "student_count": 35,
      "created_at": "2025-10-01T10:00:00Z",
      "updated_at": "2025-10-01T10:00:00Z"
    },
    {
      "id": 2,
      "school": 1,
      "school_name": "Green Valley School",
      "name": "Class 10",
      "section": "B",
      "student_count": 32,
      "created_at": "2025-10-01T10:05:00Z",
      "updated_at": "2025-10-01T10:05:00Z"
    }
  ]
}
```

---

### 2. Create ClassRoom
**Endpoint:** `POST /classrooms/`

**Description:** Create a new classroom. Prevents duplicate class-section combinations.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "name": "Class 11",
  "section": "A"
}
```

**Field Descriptions:**
- `name` (string, required): Class name (e.g., "Class 10", "Grade 5")
- `section` (string, required): Section identifier (e.g., "A", "B", "Science")
- `school` (int, optional): School ID (only for superuser, auto-assigned for school_admin)

**Success Response (201 Created):**
```json
{
  "message": "ClassRoom created successfully",
  "classroom": {
    "id": 16,
    "school": 1,
    "school_name": "Green Valley School",
    "name": "Class 11",
    "section": "A",
    "student_count": 0,
    "created_at": "2025-11-02T15:00:00Z",
    "updated_at": "2025-11-02T15:00:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "ClassRoom with name \"Class 11\" and section \"A\" already exists in your school."
}
```

---

### 3. Get ClassRoom Details
**Endpoint:** `GET /classrooms/{id}/`

**Description:** Get detailed information about a specific classroom with student count.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "name": "Class 10",
  "section": "A",
  "student_count": 35,
  "created_at": "2025-10-01T10:00:00Z",
  "updated_at": "2025-10-01T10:00:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### 4. Update ClassRoom (Full)
**Endpoint:** `PUT /classrooms/{id}/`

**Description:** Full update of classroom details. Prevents duplicate class-section combinations.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "name": "Class 10",
  "section": "C"
}
```

**Success Response (200 OK):**
```json
{
  "message": "ClassRoom updated successfully",
  "classroom": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "name": "Class 10",
    "section": "C",
    "student_count": 35,
    "created_at": "2025-10-01T10:00:00Z",
    "updated_at": "2025-11-02T15:10:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "ClassRoom with name \"Class 10\" and section \"C\" already exists in your school."
}
```

---

### 5. Update ClassRoom (Partial)
**Endpoint:** `PATCH /classrooms/{id}/`

**Description:** Partial update of classroom details (only send fields to update).

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "section": "D"
}
```

**Success Response (200 OK):**
```json
{
  "message": "ClassRoom updated successfully",
  "classroom": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "name": "Class 10",
    "section": "D",
    "student_count": 35,
    "created_at": "2025-10-01T10:00:00Z",
    "updated_at": "2025-11-02T15:15:00Z"
  }
}
```

---

### 6. Delete ClassRoom
**Endpoint:** `DELETE /classrooms/{id}/`

**Description:** Delete a classroom permanently. Prevents deletion if classroom has enrolled students.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (204 No Content):**
```json
{
  "message": "ClassRoom \"Class 10 - A\" deleted successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Cannot delete classroom. It has 35 student(s) enrolled. Please reassign students first."
}
```

---

### 7. List ClassRooms with Students
**Endpoint:** `GET /classrooms/with-students/`

**Description:** Get classrooms that have at least one student enrolled.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `search` (string): Search in name, section
- `ordering` (string): Order by field

**Success Response (200 OK):**
```json
{
  "count": 12,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "name": "Class 10",
      "section": "A",
      "student_count": 35,
      "created_at": "2025-10-01T10:00:00Z",
      "updated_at": "2025-10-01T10:00:00Z"
    }
  ]
}
```

---

### 8. List Empty ClassRooms
**Endpoint:** `GET /classrooms/empty/`

**Description:** Get empty classrooms (no students enrolled).

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `search` (string): Search in name, section
- `ordering` (string): Order by field

**Success Response (200 OK):**
```json
{
  "count": 3,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 15,
      "school": 1,
      "school_name": "Green Valley School",
      "name": "Class 12",
      "section": "C",
      "student_count": 0,
      "created_at": "2025-11-01T10:00:00Z",
      "updated_at": "2025-11-01T10:00:00Z"
    }
  ]
}
```

---

### 9. Get ClassRoom Students
**Endpoint:** `GET /classrooms/{id}/students/`

**Description:** Get all students enrolled in a specific classroom.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "classroom": {
    "id": 1,
    "name": "Class 10",
    "section": "A"
  },
  "student_count": 35,
  "students": [
    {
      "id": 1,
      "admission_no": "GVS2025001",
      "first_name": "Rahul",
      "last_name": "Sharma",
      "dob": "2010-05-15",
      "gender": "male",
      "mobile": "9876543210",
      "address": "123 Main Street",
      "parent_guardian_name": "Mr. Suresh Sharma",
      "parent_guardian_contact": "9876543211",
      "enrollment_status": "active",
      "created_at": "2025-09-01T10:00:00Z",
      "updated_at": "2025-09-01T10:00:00Z"
    }
  ]
}
```

---

## �‍🎓 Student Management APIs (School Admin)

### 1. List All Students
**Endpoint:** `GET /students/`

**Description:** Get paginated list of school's students with filtering, searching, and ordering.

**Auth Required:** Yes (School Admin, Staff for own school; Student for own record; Superuser for all)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number (default: 1)
- `page_size` (int): Items per page (default: 20, max: 100)
- `classroom` (int): Filter by classroom ID
- `enrollment_status` (string): Filter by status (active/inactive)
- `gender` (string): Filter by gender (male/female/other)
- `search` (string): Search in admission_no, first_name, last_name, mobile, parent contact
- `ordering` (string): Order by field (first_name, last_name, admission_no, created_at)

**Example Requests:**
```
GET /students/                           # All students
GET /students/?classroom=1               # Students in classroom 1
GET /students/?enrollment_status=active  # Only active students
GET /students/?gender=female             # Female students only
GET /students/?search=STU2025            # Search by admission no
GET /students/?ordering=first_name       # Order by first name
```

**Success Response (200 OK):**
```json
{
  "count": 150,
  "next": "http://127.0.0.1:8000/api/v1/school/students/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "classroom": 1,
      "classroom_name": "Class 10",
      "admission_no": "GVS2025001",
      "first_name": "Rahul",
      "last_name": "Sharma",
      "full_name": "Rahul Sharma",
      "dob": "2010-05-15",
      "age": 15,
      "gender": "male",
      "mobile": "9876543210",
      "address": "123 Main Street, New Delhi",
      "parent_guardian_name": "Mr. Suresh Sharma",
      "parent_guardian_contact": "9876543211",
      "enrollment_status": "active",
      "created_at": "2025-09-01T10:00:00Z",
      "updated_at": "2025-09-01T10:00:00Z"
    }
  ]
}
```

---

### 2. Create Student
**Endpoint:** `POST /students/`

**Description:** Create a new student. Prevents duplicate admission numbers within school.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "classroom": 1,
  "admission_no": "GVS2025150",
  "first_name": "Priya",
  "last_name": "Kumar",
  "dob": "2011-03-20",
  "gender": "female",
  "mobile": "9988776655",
  "address": "456 Park Avenue, Mumbai",
  "parent_guardian_name": "Mrs. Anjali Kumar",
  "parent_guardian_contact": "9988776656",
  "enrollment_status": "active"
}
```

**Field Descriptions:**
- `classroom` (int, required): Classroom ID
- `admission_no` (string, required): Unique admission number
- `first_name` (string, required): Student's first name
- `last_name` (string, required): Student's last name
- `dob` (date, required): Date of birth (YYYY-MM-DD)
- `gender` (string, required): male/female/other
- `mobile` (string, optional): Student's mobile number
- `address` (text, optional): Residential address
- `parent_guardian_name` (string, required): Parent/Guardian name
- `parent_guardian_contact` (string, required): Parent/Guardian contact
- `enrollment_status` (string, optional): active/inactive (default: active)
- `school` (int, optional): School ID (only for superuser, auto-assigned for school_admin)

**Success Response (201 Created):**
```json
{
  "message": "Student created successfully",
  "student": {
    "id": 151,
    "school": 1,
    "school_name": "Green Valley School",
    "classroom": 1,
    "classroom_name": "Class 10",
    "admission_no": "GVS2025150",
    "first_name": "Priya",
    "last_name": "Kumar",
    "full_name": "Priya Kumar",
    "dob": "2011-03-20",
    "age": 14,
    "gender": "female",
    "mobile": "9988776655",
    "address": "456 Park Avenue, Mumbai",
    "parent_guardian_name": "Mrs. Anjali Kumar",
    "parent_guardian_contact": "9988776656",
    "enrollment_status": "active",
    "created_at": "2025-11-02T16:00:00Z",
    "updated_at": "2025-11-02T16:00:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Student with admission number \"GVS2025150\" already exists in your school."
}
```

---

### 3. Get Student Details
**Endpoint:** `GET /students/{id}/`

**Description:** Get detailed information about a specific student.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "classroom": 1,
  "classroom_name": "Class 10",
  "admission_no": "GVS2025001",
  "first_name": "Rahul",
  "last_name": "Sharma",
  "full_name": "Rahul Sharma",
  "dob": "2010-05-15",
  "age": 15,
  "gender": "male",
  "mobile": "9876543210",
  "address": "123 Main Street, New Delhi",
  "parent_guardian_name": "Mr. Suresh Sharma",
  "parent_guardian_contact": "9876543211",
  "enrollment_status": "active",
  "created_at": "2025-09-01T10:00:00Z",
  "updated_at": "2025-09-01T10:00:00Z"
}
```

---

### 4. Update Student (Full)
**Endpoint:** `PUT /students/{id}/`

**Description:** Full update of student details. Prevents duplicate admission numbers.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "classroom": 2,
  "admission_no": "GVS2025001",
  "first_name": "Rahul",
  "last_name": "Sharma",
  "dob": "2010-05-15",
  "gender": "male",
  "mobile": "9876543210",
  "address": "123 Main Street, New Delhi",
  "parent_guardian_name": "Mr. Suresh Sharma",
  "parent_guardian_contact": "9876543211",
  "enrollment_status": "active"
}
```

**Success Response (200 OK):**
```json
{
  "message": "Student updated successfully",
  "student": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "classroom": 2,
    "classroom_name": "Class 11",
    "admission_no": "GVS2025001",
    "first_name": "Rahul",
    "last_name": "Sharma",
    "full_name": "Rahul Sharma",
    "dob": "2010-05-15",
    "age": 15,
    "gender": "male",
    "mobile": "9876543210",
    "address": "123 Main Street, New Delhi",
    "parent_guardian_name": "Mr. Suresh Sharma",
    "parent_guardian_contact": "9876543211",
    "enrollment_status": "active",
    "created_at": "2025-09-01T10:00:00Z",
    "updated_at": "2025-11-02T16:10:00Z"
  }
}
```

---

### 5. Update Student (Partial)
**Endpoint:** `PATCH /students/{id}/`

**Description:** Partial update of student details (only send fields to update).

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "mobile": "9999888877",
  "enrollment_status": "inactive"
}
```

**Success Response (200 OK):**
```json
{
  "message": "Student updated successfully",
  "student": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "classroom": 2,
    "classroom_name": "Class 11",
    "admission_no": "GVS2025001",
    "first_name": "Rahul",
    "last_name": "Sharma",
    "full_name": "Rahul Sharma",
    "dob": "2010-05-15",
    "age": 15,
    "gender": "male",
    "mobile": "9999888877",
    "address": "123 Main Street, New Delhi",
    "parent_guardian_name": "Mr. Suresh Sharma",
    "parent_guardian_contact": "9876543211",
    "enrollment_status": "inactive",
    "created_at": "2025-09-01T10:00:00Z",
    "updated_at": "2025-11-02T16:15:00Z"
  }
}
```

---

### 6. Delete Student
**Endpoint:** `DELETE /students/{id}/`

**Description:** Delete a student permanently. Prevents deletion if student has user account or fee records.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (204 No Content):**
```json
{
  "message": "Student \"Rahul Sharma\" deleted successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Cannot delete student. Student has a user account. Please delete the user account first or use deactivation instead."
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Cannot delete student. Student has 12 fee record(s). Consider marking as inactive instead."
}
```

---

### 7. List Active Students
**Endpoint:** `GET /students/active/`

**Description:** Get all students with active enrollment status.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `classroom` (int): Filter by classroom
- `search` (string): Search in name, admission_no, etc.
- `ordering` (string): Order by field

**Success Response (200 OK):**
```json
{
  "count": 140,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "classroom": 1,
      "classroom_name": "Class 10",
      "admission_no": "GVS2025001",
      "first_name": "Rahul",
      "last_name": "Sharma",
      "full_name": "Rahul Sharma",
      "dob": "2010-05-15",
      "age": 15,
      "gender": "male",
      "mobile": "9876543210",
      "address": "123 Main Street, New Delhi",
      "parent_guardian_name": "Mr. Suresh Sharma",
      "parent_guardian_contact": "9876543211",
      "enrollment_status": "active",
      "created_at": "2025-09-01T10:00:00Z",
      "updated_at": "2025-09-01T10:00:00Z"
    }
  ]
}
```

---

### 8. List Inactive Students
**Endpoint:** `GET /students/inactive/`

**Description:** Get all students with inactive enrollment status.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `classroom` (int): Filter by classroom
- `search` (string): Search in name, admission_no, etc.
- `ordering` (string): Order by field

**Success Response (200 OK):**
```json
{
  "count": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 25,
      "school": 1,
      "school_name": "Green Valley School",
      "classroom": 1,
      "classroom_name": "Class 10",
      "admission_no": "GVS2025025",
      "first_name": "Amit",
      "last_name": "Patel",
      "full_name": "Amit Patel",
      "dob": "2010-08-10",
      "age": 15,
      "gender": "male",
      "mobile": "9123456789",
      "address": "789 Lake Road, Bangalore",
      "parent_guardian_name": "Mr. Rajesh Patel",
      "parent_guardian_contact": "9123456790",
      "enrollment_status": "inactive",
      "created_at": "2025-09-01T10:30:00Z",
      "updated_at": "2025-10-15T14:20:00Z"
    }
  ]
}
```

---

### 9. Create User for Student
**Endpoint:** `POST /students/{id}/create-user/`

**Description:** Create login credentials for a student to access their fee records.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "username": "rahul_sharma_gvs",
  "password": "SecurePassword123!"
}
```

**Field Descriptions:**
- `username` (string, required): Unique username for login
- `password` (string, required): Password for the account

**Success Response (201 Created):**
```json
{
  "message": "User account created successfully",
  "user": {
    "id": 45,
    "username": "rahul_sharma_gvs",
    "role": "student",
    "student": {
      "id": 1,
      "name": "Rahul Sharma",
      "admission_no": "GVS2025001"
    }
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Student already has a user account with username: rahul_sharma_gvs"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Username \"rahul_sharma_gvs\" is already taken. Please choose a different username."
}
```

---

### 10. Get Students by Classroom
**Endpoint:** `GET /students/by-classroom/?classroom_id=1`

**Description:** List all students in a specific classroom.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `classroom_id` (int, required): Classroom ID

**Success Response (200 OK):**
```json
{
  "count": 35,
  "classroom_id": "1",
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "classroom": 1,
      "classroom_name": "Class 10",
      "admission_no": "GVS2025001",
      "first_name": "Rahul",
      "last_name": "Sharma",
      "full_name": "Rahul Sharma",
      "dob": "2010-05-15",
      "age": 15,
      "gender": "male",
      "mobile": "9876543210",
      "address": "123 Main Street, New Delhi",
      "parent_guardian_name": "Mr. Suresh Sharma",
      "parent_guardian_contact": "9876543211",
      "enrollment_status": "active",
      "created_at": "2025-09-01T10:00:00Z",
      "updated_at": "2025-09-01T10:00:00Z"
    }
  ]
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "classroom_id query parameter is required"
}
```

---

## �📋 Response Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | OK | Request successful |
| 201 | Created | Resource created successfully |
| 400 | Bad Request | Invalid request data or validation error |
| 401 | Unauthorized | Missing or invalid authentication token |
| 403 | Forbidden | Insufficient permissions or subscription expired |
| 404 | Not Found | Resource not found |
| 500 | Internal Server Error | Server error |

---

## ⚠️ Error Handling

### Standard Error Response Format:
```json
{
  "detail": "Error message here"
}
```

### Validation Error Response Format:
```json
{
  "field_name": ["Error message for this field"],
  "another_field": ["Another error message"]
}
```

### Common Error Messages:

**Authentication Errors:**
- `"Invalid username or password."`
- `"This account has been disabled."`
- `"Authentication credentials were not provided."`
- `"Token is invalid or expired"`

**Permission Errors:**
- `"Your school subscription has expired. Please contact the administrator."`
- `"Only superusers can access this resource."`
- `"Only school administrators can access this resource."`
- `"You can only access data from your own school."`
- `"You can only access your own data."`

**Validation Errors:**
- `"A school with this name already exists."`
- `"A user with this username already exists."`
- `"Passwords do not match."`
- `"This field is required."`

---

## 🔒 JWT Token Usage

**Include JWT token in request headers:**
```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

**Token Lifetime:**
- Access Token: 1 hour
- Refresh Token: 7 days

**Token Refresh Flow:**
1. Use access token for API requests
2. When access token expires (401 error), use refresh token
3. Call `/auth/token/refresh/` with refresh token
4. Get new access token (and optionally new refresh token)
5. Continue making API requests with new access token

---

## 🌐 CORS Configuration

**Allowed Origins:**
- `http://localhost:3000`
- `http://127.0.0.1:3000`

**Credentials:** Allowed

---

## 📝 Notes

1. **Subscription Check**: All endpoints (except auth) check for active subscription for school users
2. **Data Isolation**: School users can only access their own school's data
3. **Role-Based Access**: Each dashboard is restricted to its respective role
4. **Superuser Access**: Superuser has access to all resources across all schools
5. **Token Blacklisting**: Logout blacklists refresh tokens to prevent reuse

---

**Last Updated:** November 2, 2025
**API Version:** v1
**Django Version:** 5.2.7
**DRF Version:** Latest
