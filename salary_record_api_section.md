# SalaryRecord Management APIs

## 💰 SalaryRecord Management APIs

**Permissions:**
- **Superuser:** Can view and manage salary records for ALL schools
- **School Admin:** Full CRUD on their own school's salary records
- **Staff:** Read-only access to their own salary records via `/salary-records/my-salary/` endpoint
- **Students:** No access

---

### 1. List All Salary Records
**Endpoint:** `GET /salary-records/`

**Description:** Get paginated list of salary records with filtering, searching, and ordering capabilities.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Results per page (default: 20, max: 100)
- `month` (int, optional): Filter by month (1-12)
- `year` (int, optional): Filter by year (e.g., 2025)
- `paid` (boolean, optional): Filter by payment status (true/false)
- `staff` (int, optional): Filter by staff ID
- `payment_mode` (string, optional): Filter by payment mode (cash/online/cheque/card)
- `search` (string, optional): Search by staff name, designation, or notes
- `ordering` (string, optional): Order results (options: year, -year, month, -month, net_salary, -net_salary, paid_on, -paid_on; default: -year,-month)

**Success Response (200 OK):**
```json
{
  "count": 85,
  "next": "http://127.0.0.1:8000/api/v1/school/salary-records/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "month": 11,
      "year": 2025,
      "base_salary": "50000.00",
      "allowances": {
        "hra": 10000.00,
        "da": 5000.00,
        "transport": 2000.00
      },
      "deductions": {
        "pf": 3000.00,
        "tax": 2000.00
      },
      "bonuses": "5000.00",
      "net_salary": "67000.00",
      "paid": false,
      "paid_on": null,
      "payment_mode": null,
      "notes": "November 2025 salary",
      "created_at": "2025-11-01T10:00:00Z",
      "updated_at": "2025-11-01T10:00:00Z"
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

### 2. Create Salary Record
**Endpoint:** `POST /salary-records/`

**Description:** Create a new salary record for a staff member. School is auto-assigned from authenticated user.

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
  "month": 11,
  "year": 2025,
  "base_salary": 50000.00,
  "allowances": {
    "hra": 10000.00,
    "da": 5000.00,
    "transport": 2000.00
  },
  "deductions": {
    "pf": 3000.00,
    "tax": 2000.00
  },
  "bonuses": 5000.00,
  "paid": false,
  "notes": "November 2025 salary"
}
```

**Field Descriptions:**
- `staff` (int, required): Staff ID
- `month` (int, required): Month (1-12)
- `year` (int, required): Year (e.g., 2025)
- `base_salary` (decimal, required): Base salary amount
- `allowances` (object, optional): Allowances breakdown (HRA, DA, transport, etc.)
- `deductions` (object, optional): Deductions breakdown (PF, tax, etc.)
- `bonuses` (decimal, optional): Bonus amount (default: 0.00)
- `paid` (boolean, optional): Payment status (default: false)
- `payment_mode` (string, optional): Payment method if paid (cash/online/cheque/card)
- `paid_on` (date, optional): Payment date (YYYY-MM-DD)
- `notes` (string, optional): Additional notes

**Net Salary Calculation:**
```
net_salary = base_salary + sum(allowances) - sum(deductions) + bonuses
```

**Success Response (201 Created):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "staff": 1,
  "staff_name": "John Doe",
  "staff_designation": "Mathematics Teacher",
  "month": 11,
  "year": 2025,
  "base_salary": "50000.00",
  "allowances": {
    "hra": 10000.00,
    "da": 5000.00,
    "transport": 2000.00
  },
  "deductions": {
    "pf": 3000.00,
    "tax": 2000.00
  },
  "bonuses": "5000.00",
  "net_salary": "67000.00",
  "paid": false,
  "paid_on": null,
  "payment_mode": null,
  "notes": "November 2025 salary",
  "created_at": "2025-11-01T10:00:00Z",
  "updated_at": "2025-11-01T10:00:00Z"
}
```

**Error Response (400 Bad Request):**
```json
{
  "staff": ["This field is required."],
  "month": ["Ensure this value is greater than or equal to 1."],
  "year": ["This field is required."]
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### 3. Get Salary Record Details
**Endpoint:** `GET /salary-records/{id}/`

**Description:** Retrieve detailed information about a specific salary record including net salary calculation.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
- `id` (int, required): Salary record ID

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "staff": 1,
  "staff_name": "John Doe",
  "staff_designation": "Mathematics Teacher",
  "month": 11,
  "year": 2025,
  "base_salary": "50000.00",
  "allowances": {
    "hra": 10000.00,
    "da": 5000.00,
    "transport": 2000.00
  },
  "deductions": {
    "pf": 3000.00,
    "tax": 2000.00
  },
  "bonuses": "5000.00",
  "net_salary": "67000.00",
  "paid": true,
  "paid_on": "2025-11-05",
  "payment_mode": "online",
  "notes": "November 2025 salary - Paid",
  "created_at": "2025-11-01T10:00:00Z",
  "updated_at": "2025-11-05T14:30:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### 4. Update Salary Record (Full)
**Endpoint:** `PUT /salary-records/{id}/`

**Description:** Complete update of salary record (all fields required).

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Salary record ID

**Request Body:**
```json
{
  "staff": 1,
  "month": 11,
  "year": 2025,
  "base_salary": 55000.00,
  "allowances": {
    "hra": 12000.00,
    "da": 5000.00,
    "transport": 2000.00
  },
  "deductions": {
    "pf": 3000.00,
    "tax": 2500.00
  },
  "bonuses": 5000.00,
  "paid": false,
  "notes": "Updated November 2025 salary"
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
  "month": 11,
  "year": 2025,
  "base_salary": "55000.00",
  "allowances": {
    "hra": 12000.00,
    "da": 5000.00,
    "transport": 2000.00
  },
  "deductions": {
    "pf": 3000.00,
    "tax": 2500.00
  },
  "bonuses": "5000.00",
  "net_salary": "73500.00",
  "paid": false,
  "paid_on": null,
  "payment_mode": null,
  "notes": "Updated November 2025 salary",
  "created_at": "2025-11-01T10:00:00Z",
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

### 5. Update Salary Record (Partial)
**Endpoint:** `PATCH /salary-records/{id}/`

**Description:** Partial update of salary record (only send fields to update).

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Salary record ID

**Request Body:**
```json
{
  "bonuses": 7000.00,
  "notes": "Performance bonus added"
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
  "month": 11,
  "year": 2025,
  "base_salary": "50000.00",
  "allowances": {
    "hra": 10000.00,
    "da": 5000.00,
    "transport": 2000.00
  },
  "deductions": {
    "pf": 3000.00,
    "tax": 2000.00
  },
  "bonuses": "7000.00",
  "net_salary": "69000.00",
  "paid": false,
  "paid_on": null,
  "payment_mode": null,
  "notes": "Performance bonus added",
  "created_at": "2025-11-01T10:00:00Z",
  "updated_at": "2025-11-02T16:00:00Z"
}
```

---

### 6. Delete Salary Record
**Endpoint:** `DELETE /salary-records/{id}/`

**Description:** Permanently delete a salary record.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
- `id` (int, required): Salary record ID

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

### 7. List Unpaid Salary Records
**Endpoint:** `GET /salary-records/unpaid/`

**Description:** Get all salary records that have not been paid yet.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- Same as List All Salary Records (page, page_size, search, ordering, etc.)

**Success Response (200 OK):**
```json
{
  "count": 25,
  "next": "http://127.0.0.1:8000/api/v1/school/salary-records/unpaid/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "month": 11,
      "year": 2025,
      "base_salary": "50000.00",
      "allowances": {
        "hra": 10000.00,
        "da": 5000.00,
        "transport": 2000.00
      },
      "deductions": {
        "pf": 3000.00,
        "tax": 2000.00
      },
      "bonuses": "5000.00",
      "net_salary": "67000.00",
      "paid": false,
      "paid_on": null,
      "payment_mode": null,
      "notes": "November 2025 salary - Unpaid",
      "created_at": "2025-11-01T10:00:00Z",
      "updated_at": "2025-11-02T10:00:00Z"
    }
  ]
}
```

---

### 8. List Paid Salary Records
**Endpoint:** `GET /salary-records/paid/`

**Description:** Get all salary records that have been paid.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- Same as List All Salary Records (page, page_size, search, ordering, etc.)

**Success Response (200 OK):**
```json
{
  "count": 60,
  "next": "http://127.0.0.1:8000/api/v1/school/salary-records/paid/?page=2",
  "previous": null,
  "results": [
    {
      "id": 2,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "month": 10,
      "year": 2025,
      "base_salary": "50000.00",
      "allowances": {
        "hra": 10000.00,
        "da": 5000.00,
        "transport": 2000.00
      },
      "deductions": {
        "pf": 3000.00,
        "tax": 2000.00
      },
      "bonuses": "5000.00",
      "net_salary": "67000.00",
      "paid": true,
      "paid_on": "2025-10-05",
      "payment_mode": "online",
      "notes": "October 2025 salary - Paid online",
      "created_at": "2025-10-01T10:00:00Z",
      "updated_at": "2025-10-05T14:30:00Z"
    }
  ]
}
```

---

### 9. Mark Salary as Paid
**Endpoint:** `POST /salary-records/{id}/mark-paid/`

**Description:** Mark a salary record as paid with payment details.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Salary record ID

**Request Body:**
```json
{
  "payment_mode": "online",
  "paid_on": "2025-11-05"
}
```

**Field Descriptions:**
- `payment_mode` (string, required): Payment method - Options: `cash`, `online`, `cheque`, `card`
- `paid_on` (date, optional): Payment date (YYYY-MM-DD). Defaults to today if not provided.

**Success Response (200 OK):**
```json
{
  "message": "Salary marked as paid successfully",
  "salary_record": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "staff": 1,
    "staff_name": "John Doe",
    "staff_designation": "Mathematics Teacher",
    "month": 11,
    "year": 2025,
    "base_salary": "50000.00",
    "allowances": {
      "hra": 10000.00,
      "da": 5000.00,
      "transport": 2000.00
    },
    "deductions": {
      "pf": 3000.00,
      "tax": 2000.00
    },
    "bonuses": "5000.00",
    "net_salary": "67000.00",
    "paid": true,
    "paid_on": "2025-11-05",
    "payment_mode": "online",
    "notes": "November 2025 salary",
    "created_at": "2025-11-01T10:00:00Z",
    "updated_at": "2025-11-05T14:30:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "This salary is already marked as paid."
}
```

**Error Response (400 Bad Request - Missing Payment Mode):**
```json
{
  "error": "payment_mode is required."
}
```

**Error Response (400 Bad Request - Invalid Payment Mode):**
```json
{
  "error": "Invalid payment_mode. Choose from: cash, online, cheque, card"
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### 10. Get My Salary (Staff)
**Endpoint:** `GET /salary-records/my-salary/`

**Description:** Get salary records for the logged-in staff member. Only accessible by staff.

**Auth Required:** Yes (Staff role only)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (int, optional): Page number (default: 1)
- `page_size` (int, optional): Results per page (default: 20)
- `ordering` (string, optional): Order results (default: -year,-month)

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
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "month": 11,
      "year": 2025,
      "base_salary": "50000.00",
      "allowances": {
        "hra": 10000.00,
        "da": 5000.00,
        "transport": 2000.00
      },
      "deductions": {
        "pf": 3000.00,
        "tax": 2000.00
      },
      "bonuses": "5000.00",
      "net_salary": "67000.00",
      "paid": true,
      "paid_on": "2025-11-05",
      "payment_mode": "online",
      "notes": "November 2025 salary",
      "created_at": "2025-11-01T10:00:00Z",
      "updated_at": "2025-11-05T14:30:00Z"
    },
    {
      "id": 2,
      "school": 1,
      "school_name": "Green Valley School",
      "staff": 1,
      "staff_name": "John Doe",
      "staff_designation": "Mathematics Teacher",
      "month": 10,
      "year": 2025,
      "base_salary": "50000.00",
      "allowances": {
        "hra": 10000.00,
        "da": 5000.00,
        "transport": 2000.00
      },
      "deductions": {
        "pf": 3000.00,
        "tax": 2000.00
      },
      "bonuses": "5000.00",
      "net_salary": "67000.00",
      "paid": true,
      "paid_on": "2025-10-05",
      "payment_mode": "online",
      "notes": "October 2025 salary",
      "created_at": "2025-10-01T10:00:00Z",
      "updated_at": "2025-10-05T14:30:00Z"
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

### 11. Generate Monthly Salaries
**Endpoint:** `POST /salary-records/generate-monthly/`

**Description:** Bulk generate salary records for all active staff members for a specific month and year. Prevents duplicate records.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "month": 11,
  "year": 2025,
  "allowances": {
    "hra": 5000.00,
    "da": 3000.00
  },
  "deductions": {
    "pf": 2000.00,
    "tax": 1000.00
  },
  "bonuses": 0
}
```

**Field Descriptions:**
- `month` (int, required): Month (1-12)
- `year` (int, required): Year (e.g., 2025)
- `school` (int, optional): School ID (required for superuser, auto-assigned for school admin)
- `allowances` (object, optional): Common allowances to apply to all staff
- `deductions` (object, optional): Common deductions to apply to all staff
- `bonuses` (decimal, optional): Common bonus amount (default: 0)

**Success Response (201 Created):**
```json
{
  "message": "Salary records generated successfully for 11/2025",
  "school": "Green Valley School",
  "month": 11,
  "year": 2025,
  "created_count": 25,
  "skipped_count": 3,
  "created_records": [
    {
      "id": 1,
      "staff_id": 1,
      "staff_name": "John Doe",
      "base_salary": "50000.00",
      "net_salary": "56000.00"
    },
    {
      "id": 2,
      "staff_id": 2,
      "staff_name": "Jane Smith",
      "base_salary": "45000.00",
      "net_salary": "51000.00"
    }
  ],
  "skipped_records": [
    {
      "staff_id": 3,
      "staff_name": "Bob Johnson",
      "reason": "Record already exists"
    }
  ]
}
```

**Error Response (400 Bad Request - Missing Fields):**
```json
{
  "error": "month and year are required."
}
```

**Error Response (400 Bad Request - Invalid Month):**
```json
{
  "error": "Invalid month or year. Month must be between 1 and 12."
}
```

**Error Response (400 Bad Request - No Active Staff):**
```json
{
  "error": "No active staff found for this school."
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

## 💡 Notes

1. **Net Salary Calculation:** 
   - Formula: `net_salary = base_salary + sum(allowances) - sum(deductions) + bonuses`
   - Automatically calculated in serializer
   - Example: 50000 + (10000 + 5000 + 2000) - (3000 + 2000) + 5000 = 67000

2. **Payment Modes:**
   - Valid options: `cash`, `online`, `cheque`, `card`
   - Required when marking salary as paid

3. **Role-Based Access:**
   - **Superuser:** Full access to all schools' salary records
   - **School Admin:** Full CRUD on own school's salary records
   - **Staff:** Can only view their own salary records via `/my-salary/` endpoint
   - **Students:** No access to salary records

4. **Subscription Check:**
   - School admins can only access if their school's subscription is active
   - Superusers bypass subscription checks

5. **Search Capabilities:**
   - Search by: Staff name, designation, notes
   - Filters: month, year, paid status, staff ID, payment mode

6. **Ordering Options:**
   - Default: `-year,-month` (newest first)
   - Available: `year`, `-year`, `month`, `-month`, `net_salary`, `-net_salary`, `paid_on`, `-paid_on`

7. **Bulk Generation:**
   - Generate salary for all active staff at once
   - Prevents duplicate records (same staff + month + year)
   - Uses staff's monthly_salary from Staff model as base_salary
   - Applies common allowances, deductions, and bonuses to all

8. **Allowances & Deductions:**
   - Stored as JSON objects
   - Common allowances: HRA (House Rent), DA (Dearness), Transport, Medical, etc.
   - Common deductions: PF (Provident Fund), Tax, Insurance, Loan, etc.
   - Flexible structure for different salary components
