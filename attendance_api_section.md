# Attendance Management APIs

## 📅 Attendance Management APIs

**Permissions:**
- **Superuser:** Can view and manage attendance records for ALL schools
- **School Admin:** Full CRUD on their own school's attendance records
- **Staff:** Read-only access to their own attendance records via `/attendance/my-attendance/` endpoint
- **Students:** No access

---

### 1. List All Attendance Records
**Endpoint:** `GET /attendance/`

**Description:** Get paginated list of attendance records with filtering, searching, and ordering capabilities.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Results per page (default: 20, max: 100)
- `date` (date, optional): Filter by date (YYYY-MM-DD)
- `status` (string, optional): Filter by status (present/absent/leave/half_day/overtime)
- `staff` (int, optional): Filter by staff ID
- `search` (string, optional): Search by staff name, designation, or notes
- `ordering` (string, optional): Order results (options: date, -date, status, hours_worked, created_at; default: -date)

**Success Response (200 OK):**
```json
{
  "count": 150,
  "next": "http://127.0.0.1:8000/api/v1/school/attendance/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "date": "2025-11-02",
      "status": "present",
      "hours_worked": 8,
      "notes": "Regular attendance",
      "created_at": "2025-11-02T09:00:00Z",
      "updated_at": "2025-11-02T09:00:00Z"
    }
  ]
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Authentication credentials were not provided."
}
```

---

### 2. Mark Attendance
**Endpoint:** `POST /attendance/`

**Description:** Mark attendance for a staff member. School is auto-assigned from authenticated user. Prevents duplicate attendance for same staff on same date.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "staff": 1,
  "date": "2025-11-02",
  "status": "present",
  "hours_worked": 8,
  "notes": "Regular attendance"
}
```

**Field Descriptions:**
- `staff` (int, required): Staff ID
- `date` (date, optional): Attendance date (YYYY-MM-DD). Defaults to today if not provided.
- `status` (string, required): Attendance status - Options: `present`, `absent`, `leave`, `half_day`, `overtime`
- `hours_worked` (int, optional): Hours worked (default: 8). Required for overtime status.
- `notes` (string, optional): Additional notes

**Success Response (201 Created):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "staff": 1,
  "staff_name": "John Doe",
  "staff_designation": "Mathematics Teacher",
  "date": "2025-11-02",
  "status": "present",
  "hours_worked": 8,
  "notes": "Regular attendance",
  "created_at": "2025-11-02T09:00:00Z",
  "updated_at": "2025-11-02T09:00:00Z"
}
```

**Error Response (400 Bad Request - Duplicate):**
```json
{
  "error": "Attendance for this staff member on 2025-11-02 already exists."
}
```

**Error Response (400 Bad Request):**
```json
{
  "staff": ["This field is required."],
  "status": ["This field is required."]
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### 3. Get Attendance Details
**Endpoint:** `GET /attendance/{id}/`

**Description:** Retrieve detailed information about a specific attendance record.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
- `id` (int, required): Attendance record ID

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "staff": 1,
  "staff_name": "John Doe",
  "staff_designation": "Mathematics Teacher",
  "date": "2025-11-02",
  "status": "overtime",
  "hours_worked": 10,
  "notes": "Extra hours for project completion",
  "created_at": "2025-11-02T09:00:00Z",
  "updated_at": "2025-11-02T18:00:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### 4. Update Attendance (Full)
**Endpoint:** `PUT /attendance/{id}/`

**Description:** Complete update of attendance record (all fields required).

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Attendance record ID

**Request Body:**
```json
{
  "staff": 1,
  "date": "2025-11-02",
  "status": "half_day",
  "hours_worked": 4,
  "notes": "Left early - medical appointment"
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "staff": 1,
  "staff_name": "John Doe",
  "staff_designation": "Mathematics Teacher",
  "date": "2025-11-02",
  "status": "half_day",
  "hours_worked": 4,
  "notes": "Left early - medical appointment",
  "created_at": "2025-11-02T09:00:00Z",
  "updated_at": "2025-11-02T15:45:00Z"
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### 5. Update Attendance (Partial)
**Endpoint:** `PATCH /attendance/{id}/`

**Description:** Partial update of attendance record (only send fields to update).

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Attendance record ID

**Request Body:**
```json
{
  "status": "overtime",
  "hours_worked": 10,
  "notes": "Overtime work for urgent task"
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "staff": 1,
  "staff_name": "John Doe",
  "staff_designation": "Mathematics Teacher",
  "date": "2025-11-02",
  "status": "overtime",
  "hours_worked": 10,
  "notes": "Overtime work for urgent task",
  "created_at": "2025-11-02T09:00:00Z",
  "updated_at": "2025-11-02T16:00:00Z"
}
```

---

### 6. Delete Attendance Record
**Endpoint:** `DELETE /attendance/{id}/`

**Description:** Permanently delete an attendance record.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
- `id` (int, required): Attendance record ID

**Success Response (204 No Content):**
```
(Empty response body)
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### 7. Today's Attendance
**Endpoint:** `GET /attendance/today/`

**Description:** Get all attendance records for today's date.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- Same as List All Attendance Records (page, page_size, search, ordering, etc.)

**Success Response (200 OK):**
```json
{
  "count": 25,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "date": "2025-11-02",
      "status": "present",
      "hours_worked": 8,
      "notes": "Regular attendance",
      "created_at": "2025-11-02T09:00:00Z",
      "updated_at": "2025-11-02T09:00:00Z"
    },
    {
      "id": 2,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 2,
      "staff_name": "Jane Smith",
      "staff_designation": "English Teacher",
      "date": "2025-11-02",
      "status": "present",
      "hours_worked": 8,
      "notes": "Regular attendance",
      "created_at": "2025-11-02T09:00:00Z",
      "updated_at": "2025-11-02T09:00:00Z"
    }
  ]
}
```

---

### 8. Mark Bulk Attendance
**Endpoint:** `POST /attendance/mark-bulk/`

**Description:** Mark attendance for multiple staff members at once. Prevents duplicate records.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "date": "2025-11-02",
  "status": "present",
  "staff_ids": [1, 2, 3, 4, 5],
  "hours_worked": 8,
  "notes": "Bulk attendance marking"
}
```

**Field Descriptions:**
- `date` (date, optional): Attendance date (YYYY-MM-DD). Defaults to today.
- `status` (string, required): Attendance status - Options: `present`, `absent`, `leave`, `half_day`, `overtime`
- `staff_ids` (array, required): List of staff IDs
- `hours_worked` (int, optional): Hours worked (default: 8)
- `notes` (string, optional): Additional notes
- `school` (int, optional): School ID (required for superuser, auto-assigned for school admin)

**Success Response (201 Created):**
```json
{
  "message": "Bulk attendance marked successfully for 2025-11-02",
  "school": "Green Valley School",
  "date": "2025-11-02",
  "status": "present",
  "created_count": 5,
  "skipped_count": 0,
  "created_records": [
    {
      "id": 1,
      "staff_id": 1,
      "staff_name": "John Doe",
      "date": "2025-11-02",
      "status": "present"
    },
    {
      "id": 2,
      "staff_id": 2,
      "staff_name": "Jane Smith",
      "date": "2025-11-02",
      "status": "present"
    }
  ],
  "skipped_records": []
}
```

**Success Response with Skipped Records:**
```json
{
  "message": "Bulk attendance marked successfully for 2025-11-02",
  "school": "Green Valley School",
  "date": "2025-11-02",
  "status": "present",
  "created_count": 3,
  "skipped_count": 2,
  "created_records": [
    {
      "id": 3,
      "staff_id": 3,
      "staff_name": "Bob Johnson",
      "date": "2025-11-02",
      "status": "present"
    }
  ],
  "skipped_records": [
    {
      "staff_id": 1,
      "staff_name": "John Doe",
      "reason": "Attendance already marked for this date"
    },
    {
      "staff_id": 10,
      "reason": "Staff not found in this school"
    }
  ]
}
```

**Error Response (400 Bad Request - Missing Fields):**
```json
{
  "error": "staff_ids and status are required."
}
```

**Error Response (400 Bad Request - Invalid Status):**
```json
{
  "error": "Invalid status. Choose from: present, absent, leave, half_day, overtime"
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### 9. Monthly Attendance Summary
**Endpoint:** `GET /attendance/monthly-summary/`

**Description:** Get monthly attendance summary with statistics and staff-wise breakdown.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `month` (int, required): Month (1-12)
- `year` (int, required): Year (e.g., 2025)
- `staff` (int, optional): Filter by specific staff member

**Success Response (200 OK):**
```json
{
  "month": 11,
  "year": 2025,
  "total_records": 450,
  "summary": {
    "present": 350,
    "absent": 30,
    "leave": 40,
    "half_day": 20,
    "overtime": 10
  },
  "staff_wise_summary": [
    {
      "staff_id": 1,
      "staff_name": "John Doe",
      "total_days": 22,
      "present": 18,
      "absent": 1,
      "leave": 2,
      "half_day": 1,
      "overtime": 0
    },
    {
      "staff_id": 2,
      "staff_name": "Jane Smith",
      "total_days": 22,
      "present": 20,
      "absent": 0,
      "leave": 1,
      "half_day": 0,
      "overtime": 1
    }
  ]
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "month and year query parameters are required."
}
```

**Error Response (400 Bad Request - Invalid Month):**
```json
{
  "error": "Invalid month or year. Month must be between 1 and 12."
}
```

---

### 10. Get My Attendance (Staff)
**Endpoint:** `GET /attendance/my-attendance/`

**Description:** Get attendance records for the logged-in staff member. Only accessible by staff.

**Auth Required:** Yes (Staff role only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Results per page (default: 20)
- `ordering` (string, optional): Order results (default: -date)

**Success Response (200 OK):**
```json
{
  "count": 25,
  "next": "http://127.0.0.1:8000/api/v1/school/attendance/my-attendance/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "date": "2025-11-02",
      "status": "present",
      "hours_worked": 8,
      "notes": "Regular attendance",
      "created_at": "2025-11-02T09:00:00Z",
      "updated_at": "2025-11-02T09:00:00Z"
    },
    {
      "id": 2,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "date": "2025-11-01",
      "status": "present",
      "hours_worked": 8,
      "notes": "Regular attendance",
      "created_at": "2025-11-01T09:00:00Z",
      "updated_at": "2025-11-01T09:00:00Z"
    }
  ]
}
```

**Error Response (403 Forbidden - Non-Staff User):**
```json
{
  "error": "Only staff members can access this endpoint."
}
```

**Error Response (400 Bad Request - No Linked Staff):**
```json
{
  "error": "No staff account linked to this user."
}
```

---

## 💡 Notes

1. **Attendance Status Options:**
   - `present` - Staff member present (8 hours default)
   - `absent` - Staff member absent
   - `leave` - Staff member on approved leave
   - `half_day` - Half day attendance (typically 4 hours)
   - `overtime` - Overtime work (requires hours_worked > 8)

2. **Duplicate Prevention:**
   - System prevents marking attendance twice for same staff on same date
   - Applies to both single and bulk attendance marking
   - Returns clear error message if duplicate attempted

3. **Role-Based Access:**
   - **Superuser:** Full access to all schools' attendance records
   - **School Admin:** Full CRUD on own school's attendance records + bulk operations
   - **Staff:** Can only view their own attendance records via `/my-attendance/` endpoint
   - **Students:** No access to attendance records

4. **Subscription Check:**
   - School admins can only access if their school's subscription is active
   - Superusers bypass subscription checks

5. **Search Capabilities:**
   - Search by: Staff name, designation, notes
   - Filters: date, status, staff ID

6. **Ordering Options:**
   - Default: `-date` (newest first)
   - Available: `date`, `-date`, `status`, `hours_worked`, `created_at`

7. **Bulk Operations:**
   - Mark attendance for multiple staff at once
   - Prevents duplicates automatically
   - Returns both created and skipped records with reasons
   - Useful for daily attendance marking

8. **Monthly Summary:**
   - Get overall statistics (present, absent, leave, half_day, overtime)
   - Staff-wise breakdown showing individual attendance records
   - Useful for payroll processing and performance tracking
   - Optional: Filter by specific staff member

9. **Hours Worked:**
   - Default: 8 hours for regular attendance
   - Can be customized for half_day (typically 4 hours)
   - Required for overtime status (hours > 8)
   - Used for overtime calculation in salary processing

10. **Best Practices:**
    - Use bulk marking for daily attendance to save time
    - Mark attendance at the start of the day
    - Use monthly summary for payroll processing
    - Update status during the day if needed (e.g., staff leaves early)
    - Staff can check their own attendance history via my-attendance
