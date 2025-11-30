## 👨‍🏫 Staff Management APIs (School Admin)

### 1. List All Staff
**Endpoint:** `GET /staff/`

**Description:** Get paginated list of school's staff members with filtering, searching, and ordering.

**Auth Required:** Yes (School Admin, Staff for own record; Superuser for all)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number (default: 1)
- `page_size` (int): Items per page (default: 20, max: 100)
- `employment_status` (string): Filter by status (active/resigned)
- `designation` (string): Filter by designation
- `search` (string): Search in name, designation, mobile, qualifications
- `ordering` (string): Order by field (name, designation, joining_date, created_at)

**Example Requests:**
```
GET /staff/                              # All staff
GET /staff/?employment_status=active     # Only active staff
GET /staff/?designation=Teacher          # Filter by designation
GET /staff/?search=Kumar                 # Search by name
GET /staff/?ordering=-joining_date       # Order by newest joined
```

**Success Response (200 OK):**
```json
{
  "count": 25,
  "next": "http://127.0.0.1:8000/api/v1/school/staff/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "name": "Dr. Rajesh Kumar",
      "designation": "Senior Teacher",
      "qualifications": "M.Sc., B.Ed.",
      "mobile": "9876543210",
      "joining_date": "2020-06-15",
      "employment_status": "active",
      "monthly_salary": "45000.00",
      "bank_account_no": "1234567890",
      "bank_name": "State Bank of India",
      "ifsc_code": "SBIN0001234",
      "years_of_service": 5,
      "created_at": "2020-06-10T10:00:00Z",
      "updated_at": "2025-11-01T14:00:00Z"
    }
  ]
}
```

---

### 2. Create Staff
**Endpoint:** `POST /staff/`

**Description:** Create a new staff member.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "name": "Dr. Rajesh Kumar",
  "designation": "Senior Teacher",
  "qualifications": "M.Sc., B.Ed.",
  "mobile": "9876543210",
  "joining_date": "2020-06-15",
  "employment_status": "active",
  "monthly_salary": 45000.00,
  "bank_account_no": "1234567890",
  "bank_name": "State Bank of India",
  "ifsc_code": "SBIN0001234"
}
```

**Field Descriptions:**
- `name` (string, required): Staff member's full name
- `designation` (string, required): Job title/position
- `qualifications` (text, optional): Educational qualifications
- `mobile` (string, required): Contact number
- `joining_date` (date, required): Date of joining (YYYY-MM-DD)
- `employment_status` (string, optional): active/resigned (default: active)
- `monthly_salary` (decimal, required): Monthly salary amount
- `bank_account_no` (string, optional): Bank account number
- `bank_name` (string, optional): Name of bank
- `ifsc_code` (string, optional): Bank IFSC code
- `school` (int, optional): School ID (only for superuser, auto-assigned for school_admin)

**Success Response (201 Created):**
```json
{
  "message": "Staff created successfully",
  "staff": {
    "id": 26,
    "school": 1,
    "school_name": "Green Valley School",
    "name": "Dr. Rajesh Kumar",
    "designation": "Senior Teacher",
    "qualifications": "M.Sc., B.Ed.",
    "mobile": "9876543210",
    "joining_date": "2020-06-15",
    "employment_status": "active",
    "monthly_salary": "45000.00",
    "bank_account_no": "1234567890",
    "bank_name": "State Bank of India",
    "ifsc_code": "SBIN0001234",
    "years_of_service": 5,
    "created_at": "2025-11-02T15:30:00Z",
    "updated_at": "2025-11-02T15:30:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "name": ["This field is required."],
  "mobile": ["This field is required."]
}
```

---

### 3. Get Staff Details
**Endpoint:** `GET /staff/{id}/`

**Description:** Get detailed information about a specific staff member.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "staff": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "name": "Dr. Rajesh Kumar",
    "designation": "Senior Teacher",
    "qualifications": "M.Sc., B.Ed.",
    "mobile": "9876543210",
    "joining_date": "2020-06-15",
    "employment_status": "active",
    "monthly_salary": "45000.00",
    "bank_account_no": "1234567890",
    "bank_name": "State Bank of India",
    "ifsc_code": "SBIN0001234",
    "years_of_service": 5,
    "created_at": "2020-06-10T10:00:00Z",
    "updated_at": "2025-11-01T14:00:00Z"
  }
}
```

---

### 4. Update Staff (Full)
**Endpoint:** `PUT /staff/{id}/`

**Description:** Full update of staff details.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "name": "Dr. Rajesh Kumar",
  "designation": "Head Teacher",
  "qualifications": "M.Sc., B.Ed., Ph.D.",
  "mobile": "9876543210",
  "joining_date": "2020-06-15",
  "employment_status": "active",
  "monthly_salary": 55000.00,
  "bank_account_no": "1234567890",
  "bank_name": "State Bank of India",
  "ifsc_code": "SBIN0001234"
}
```

**Success Response (200 OK):**
```json
{
  "message": "Staff updated successfully",
  "staff": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "name": "Dr. Rajesh Kumar",
    "designation": "Head Teacher",
    "qualifications": "M.Sc., B.Ed., Ph.D.",
    "mobile": "9876543210",
    "joining_date": "2020-06-15",
    "employment_status": "active",
    "monthly_salary": "55000.00",
    "bank_account_no": "1234567890",
    "bank_name": "State Bank of India",
    "ifsc_code": "SBIN0001234",
    "years_of_service": 5,
    "created_at": "2020-06-10T10:00:00Z",
    "updated_at": "2025-11-02T15:45:00Z"
  }
}
```

---

### 5. Update Staff (Partial)
**Endpoint:** `PATCH /staff/{id}/`

**Description:** Partial update of staff details (only send fields to update).

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "mobile": "9999888877",
  "employment_status": "resigned"
}
```

**Success Response (200 OK):**
```json
{
  "message": "Staff updated successfully",
  "staff": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "name": "Dr. Rajesh Kumar",
    "designation": "Head Teacher",
    "qualifications": "M.Sc., B.Ed., Ph.D.",
    "mobile": "9999888877",
    "joining_date": "2020-06-15",
    "employment_status": "resigned",
    "monthly_salary": "55000.00",
    "bank_account_no": "1234567890",
    "bank_name": "State Bank of India",
    "ifsc_code": "SBIN0001234",
    "years_of_service": 5,
    "created_at": "2020-06-10T10:00:00Z",
    "updated_at": "2025-11-02T16:00:00Z"
  }
}
```

---

### 6. Delete Staff
**Endpoint:** `DELETE /staff/{id}/`

**Description:** Delete a staff member permanently. Prevents deletion if staff has salary records or attendance.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (204 No Content):**
```json
{
  "message": "Staff \"Dr. Rajesh Kumar\" deleted successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Cannot delete staff. Staff has 24 salary record(s) and 180 attendance record(s). Consider marking as \"resigned\" instead."
}
```

---

### 7. List Active Staff
**Endpoint:** `GET /staff/active/`

**Description:** Get all staff members with active employment status.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `search` (string): Search in name, designation, etc.
- `ordering` (string): Order by field

**Success Response (200 OK):**
```json
{
  "count": 22,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "name": "Dr. Rajesh Kumar",
      "designation": "Head Teacher",
      "qualifications": "M.Sc., B.Ed., Ph.D.",
      "mobile": "9876543210",
      "joining_date": "2020-06-15",
      "employment_status": "active",
      "monthly_salary": "55000.00",
      "bank_account_no": "1234567890",
      "bank_name": "State Bank of India",
      "ifsc_code": "SBIN0001234",
      "years_of_service": 5,
      "created_at": "2020-06-10T10:00:00Z",
      "updated_at": "2025-11-01T14:00:00Z"
    }
  ]
}
```

---

### 8. List Resigned Staff
**Endpoint:** `GET /staff/resigned/`

**Description:** Get all staff members with resigned employment status.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int): Page number
- `page_size` (int): Items per page
- `search` (string): Search in name, designation, etc.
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
      "name": "Ms. Priya Sharma",
      "designation": "Junior Teacher",
      "qualifications": "B.Sc., B.Ed.",
      "mobile": "9988776655",
      "joining_date": "2021-08-01",
      "employment_status": "resigned",
      "monthly_salary": "30000.00",
      "bank_account_no": "9876543210",
      "bank_name": "HDFC Bank",
      "ifsc_code": "HDFC0001234",
      "years_of_service": 4,
      "created_at": "2021-07-25T10:00:00Z",
      "updated_at": "2025-10-15T14:00:00Z"
    }
  ]
}
```

---

### 9. Create User for Staff
**Endpoint:** `POST /staff/{id}/create-user/`

**Description:** Create login credentials for a staff member to access their salary and attendance records.

**Auth Required:** Yes (School Admin or Superuser only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Body:**
```json
{
  "username": "rajesh_kumar_gvs",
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
    "id": 15,
    "username": "rajesh_kumar_gvs",
    "role": "staff",
    "staff": {
      "id": 1,
      "name": "Dr. Rajesh Kumar",
      "designation": "Head Teacher"
    }
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Staff already has a user account with username: rajesh_kumar_gvs"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Username \"rajesh_kumar_gvs\" is already taken. Please choose a different username."
}
```

---
