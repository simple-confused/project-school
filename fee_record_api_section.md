# FeeRecord Management APIs

## 🧾 FeeRecord Management APIs

**Permissions:**
- **Superuser:** Can view and manage fee records for ALL schools
- **School Admin:** Full CRUD on their own school's fee records
- **Staff:** Read-only access to fee records
- **Students:** Can view their own fee records via `/fee-records/my-fees/` endpoint

---

### 1. List All Fee Records
**Endpoint:** `GET /fee-records/`

**Description:** Get paginated list of fee records with filtering, searching, and ordering capabilities.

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
- `academic_year` (string, optional): Filter by academic year (e.g., "2025-2026")
- `paid` (boolean, optional): Filter by payment status (true/false)
- `student` (int, optional): Filter by student ID
- `search` (string, optional): Search by student name, admission number, or academic year
- `ordering` (string, optional): Order results (options: year, -year, month, -month, paid_on, -paid_on; default: -year,-month)

**Success Response (200 OK):**
```json
{
  "count": 125,
  "next": "http://127.0.0.1:8000/api/v1/school/fee-records/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "student": 1,
      "student_name": "Rahul Sharma",
      "student_admission_no": "GVS2025001",
      "month": 11,
      "year": 2025,
      "academic_year": "2025-2026",
      "total_amount": "5000.00",
      "fee_components": {
        "tuition": 3000.00,
        "transport": 1000.00,
        "library": 500.00,
        "sports": 500.00
      },
      "late_fee": "100.00",
      "discount": "200.00",
      "final_amount": "4900.00",
      "paid": false,
      "paid_on": null,
      "payment_mode": null,
      "notes": "November 2025 fee",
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

### 2. Create Fee Record
**Endpoint:** `POST /fee-records/`

**Description:** Create a new fee record for a student. School is auto-assigned from authenticated user.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "student": 1,
  "month": 11,
  "year": 2025,
  "academic_year": "2025-2026",
  "total_amount": 5000.00,
  "fee_components": {
    "tuition": 3000.00,
    "transport": 1000.00,
    "library": 500.00,
    "sports": 500.00
  },
  "late_fee": 0.00,
  "discount": 0.00,
  "paid": false,
  "notes": "November 2025 fee"
}
```

**Field Descriptions:**
- `student` (int, required): Student ID
- `month` (int, required): Month (1-12)
- `year` (int, required): Year (e.g., 2025)
- `academic_year` (string, required): Academic year (e.g., "2025-2026")
- `total_amount` (decimal, required): Base fee amount
- `fee_components` (object, optional): Breakdown of fees (tuition, transport, library, etc.)
- `late_fee` (decimal, optional): Late payment fee (default: 0.00)
- `discount` (decimal, optional): Discount amount (default: 0.00)
- `paid` (boolean, optional): Payment status (default: false)
- `payment_mode` (string, optional): Payment method if paid (cash/online/cheque/card)
- `paid_on` (date, optional): Payment date (YYYY-MM-DD)
- `notes` (string, optional): Additional notes

**Success Response (201 Created):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "student": 1,
  "student_name": "Rahul Sharma",
  "student_admission_no": "GVS2025001",
  "month": 11,
  "year": 2025,
  "academic_year": "2025-2026",
  "total_amount": "5000.00",
  "fee_components": {
    "tuition": 3000.00,
    "transport": 1000.00,
    "library": 500.00,
    "sports": 500.00
  },
  "late_fee": "0.00",
  "discount": "0.00",
  "final_amount": "5000.00",
  "paid": false,
  "paid_on": null,
  "payment_mode": null,
  "notes": "November 2025 fee",
  "created_at": "2025-11-01T10:00:00Z",
  "updated_at": "2025-11-01T10:00:00Z"
}
```

**Error Response (400 Bad Request):**
```json
{
  "student": ["This field is required."],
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

### 3. Get Fee Record Details
**Endpoint:** `GET /fee-records/{id}/`

**Description:** Retrieve detailed information about a specific fee record including final amount calculation.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
- `id` (int, required): Fee record ID

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "student": 1,
  "student_name": "Rahul Sharma",
  "student_admission_no": "GVS2025001",
  "month": 11,
  "year": 2025,
  "academic_year": "2025-2026",
  "total_amount": "5000.00",
  "fee_components": {
    "tuition": 3000.00,
    "transport": 1000.00,
    "library": 500.00,
    "sports": 500.00
  },
  "late_fee": "100.00",
  "discount": "200.00",
  "final_amount": "4900.00",
  "paid": false,
  "paid_on": null,
  "payment_mode": null,
  "notes": "November 2025 fee with late fee",
  "created_at": "2025-11-01T10:00:00Z",
  "updated_at": "2025-11-02T14:30:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Not found."
}
```

---

### 4. Update Fee Record (Full)
**Endpoint:** `PUT /fee-records/{id}/`

**Description:** Complete update of fee record (all fields required).

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Fee record ID

**Request Body:**
```json
{
  "student": 1,
  "month": 11,
  "year": 2025,
  "academic_year": "2025-2026",
  "total_amount": 5500.00,
  "fee_components": {
    "tuition": 3500.00,
    "transport": 1000.00,
    "library": 500.00,
    "sports": 500.00
  },
  "late_fee": 100.00,
  "discount": 200.00,
  "paid": false,
  "notes": "Updated fee with late fee and discount"
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "student": 1,
  "student_name": "Rahul Sharma",
  "student_admission_no": "GVS2025001",
  "month": 11,
  "year": 2025,
  "academic_year": "2025-2026",
  "total_amount": "5500.00",
  "fee_components": {
    "tuition": 3500.00,
    "transport": 1000.00,
    "library": 500.00,
    "sports": 500.00
  },
  "late_fee": "100.00",
  "discount": "200.00",
  "final_amount": "5400.00",
  "paid": false,
  "paid_on": null,
  "payment_mode": null,
  "notes": "Updated fee with late fee and discount",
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

### 5. Update Fee Record (Partial)
**Endpoint:** `PATCH /fee-records/{id}/`

**Description:** Partial update of fee record (only send fields to update).

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Fee record ID

**Request Body:**
```json
{
  "late_fee": 100.00,
  "notes": "Late payment fee added"
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "school": 1,
  "school_name": "Green Valley School",
  "student": 1,
  "student_name": "Rahul Sharma",
  "student_admission_no": "GVS2025001",
  "month": 11,
  "year": 2025,
  "academic_year": "2025-2026",
  "total_amount": "5000.00",
  "fee_components": {
    "tuition": 3000.00,
    "transport": 1000.00,
    "library": 500.00,
    "sports": 500.00
  },
  "late_fee": "100.00",
  "discount": "0.00",
  "final_amount": "5100.00",
  "paid": false,
  "paid_on": null,
  "payment_mode": null,
  "notes": "Late payment fee added",
  "created_at": "2025-11-01T10:00:00Z",
  "updated_at": "2025-11-02T16:00:00Z"
}
```

---

### 6. Delete Fee Record
**Endpoint:** `DELETE /fee-records/{id}/`

**Description:** Permanently delete a fee record.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
- `id` (int, required): Fee record ID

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

### 7. List Unpaid Fee Records
**Endpoint:** `GET /fee-records/unpaid/`

**Description:** Get all fee records that have not been paid yet.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- Same as List All Fee Records (page, page_size, search, ordering, etc.)

**Success Response (200 OK):**
```json
{
  "count": 45,
  "next": "http://127.0.0.1:8000/api/v1/school/fee-records/unpaid/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "school": 1,
      "school_name": "Green Valley School",
      "student": 1,
      "student_name": "Rahul Sharma",
      "student_admission_no": "GVS2025001",
      "month": 11,
      "year": 2025,
      "academic_year": "2025-2026",
      "total_amount": "5000.00",
      "fee_components": {
        "tuition": 3000.00,
        "transport": 1000.00,
        "library": 500.00,
        "sports": 500.00
      },
      "late_fee": "100.00",
      "discount": "0.00",
      "final_amount": "5100.00",
      "paid": false,
      "paid_on": null,
      "payment_mode": null,
      "notes": "November 2025 fee - Unpaid",
      "created_at": "2025-11-01T10:00:00Z",
      "updated_at": "2025-11-02T10:00:00Z"
    }
  ]
}
```

---

### 8. List Paid Fee Records
**Endpoint:** `GET /fee-records/paid/`

**Description:** Get all fee records that have been paid.

**Auth Required:** Yes

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- Same as List All Fee Records (page, page_size, search, ordering, etc.)

**Success Response (200 OK):**
```json
{
  "count": 80,
  "next": "http://127.0.0.1:8000/api/v1/school/fee-records/paid/?page=2",
  "previous": null,
  "results": [
    {
      "id": 2,
      "school": 1,
      "school_name": "Green Valley School",
      "student": 1,
      "student_name": "Rahul Sharma",
      "student_admission_no": "GVS2025001",
      "month": 10,
      "year": 2025,
      "academic_year": "2025-2026",
      "total_amount": "5000.00",
      "fee_components": {
        "tuition": 3000.00,
        "transport": 1000.00,
        "library": 500.00,
        "sports": 500.00
      },
      "late_fee": "0.00",
      "discount": "0.00",
      "final_amount": "5000.00",
      "paid": true,
      "paid_on": "2025-10-05",
      "payment_mode": "online",
      "notes": "October 2025 fee - Paid online",
      "created_at": "2025-10-01T10:00:00Z",
      "updated_at": "2025-10-05T14:30:00Z"
    }
  ]
}
```

---

### 9. Mark Fee as Paid
**Endpoint:** `POST /fee-records/{id}/mark-paid/`

**Description:** Mark a fee record as paid with payment details.

**Auth Required:** Yes (School Admin or Superuser)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
- `id` (int, required): Fee record ID

**Request Body:**
```json
{
  "payment_mode": "cash",
  "paid_on": "2025-11-02"
}
```

**Field Descriptions:**
- `payment_mode` (string, required): Payment method - Options: `cash`, `online`, `cheque`, `card`
- `paid_on` (date, optional): Payment date (YYYY-MM-DD). Defaults to today if not provided.

**Success Response (200 OK):**
```json
{
  "message": "Fee marked as paid successfully",
  "fee_record": {
    "id": 1,
    "school": 1,
    "school_name": "Green Valley School",
    "student": 1,
    "student_name": "Rahul Sharma",
    "student_admission_no": "GVS2025001",
    "month": 11,
    "year": 2025,
    "academic_year": "2025-2026",
    "total_amount": "5000.00",
    "fee_components": {
      "tuition": 3000.00,
      "transport": 1000.00,
      "library": 500.00,
      "sports": 500.00
    },
    "late_fee": "100.00",
    "discount": "0.00",
    "final_amount": "5100.00",
    "paid": true,
    "paid_on": "2025-11-02",
    "payment_mode": "cash",
    "notes": "November 2025 fee",
    "created_at": "2025-11-01T10:00:00Z",
    "updated_at": "2025-11-02T16:30:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "This fee is already marked as paid."
}
```

**Error Response (400 Bad Request - Invalid Payment Mode):**
```json
{
  "payment_mode": ["\"credit\" is not a valid choice. Choose from: cash, online, cheque, card"]
}
```

**Error Response (403 Forbidden):**
```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### 10. Get My Fees (Student)
**Endpoint:** `GET /fee-records/my-fees/`

**Description:** Get fee records for the logged-in student. Only accessible by students.

**Auth Required:** Yes (Student role only)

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
      "student": 1,
      "student_name": "Rahul Sharma",
      "student_admission_no": "GVS2025001",
      "month": 11,
      "year": 2025,
      "academic_year": "2025-2026",
      "total_amount": "5000.00",
      "fee_components": {
        "tuition": 3000.00,
        "transport": 1000.00,
        "library": 500.00,
        "sports": 500.00
      },
      "late_fee": "100.00",
      "discount": "0.00",
      "final_amount": "5100.00",
      "paid": true,
      "paid_on": "2025-11-02",
      "payment_mode": "cash",
      "notes": "November 2025 fee",
      "created_at": "2025-11-01T10:00:00Z",
      "updated_at": "2025-11-02T16:30:00Z"
    },
    {
      "id": 2,
      "school": 1,
      "school_name": "Green Valley School",
      "student": 1,
      "student_name": "Rahul Sharma",
      "student_admission_no": "GVS2025001",
      "month": 10,
      "year": 2025,
      "academic_year": "2025-2026",
      "total_amount": "5000.00",
      "fee_components": {
        "tuition": 3000.00,
        "transport": 1000.00,
        "library": 500.00,
        "sports": 500.00
      },
      "late_fee": "0.00",
      "discount": "0.00",
      "final_amount": "5000.00",
      "paid": true,
      "paid_on": "2025-10-05",
      "payment_mode": "online",
      "notes": "October 2025 fee",
      "created_at": "2025-10-01T10:00:00Z",
      "updated_at": "2025-10-05T14:30:00Z"
    }
  ]
}
```

**Error Response (403 Forbidden - Non-Student User):**
```json
{
  "error": "Only students can access this endpoint."
}
```

**Error Response (400 Bad Request - No Linked Student):**
```json
{
  "error": "No student account linked to this user."
}
```

---

## 💡 Notes

1. **Final Amount Calculation:** 
   - Formula: `final_amount = total_amount + late_fee - discount`
   - Automatically calculated in serializer

2. **Payment Modes:**
   - Valid options: `cash`, `online`, `cheque`, `card`
   - Required when marking fee as paid

3. **Role-Based Access:**
   - **Superuser:** Full access to all schools' fee records
   - **School Admin:** Full CRUD on own school's fee records
   - **Staff:** Read-only access to view fee records
   - **Students:** Can only view their own fee records via `/my-fees/` endpoint

4. **Subscription Check:**
   - School admins can only access if their school's subscription is active
   - Superusers bypass subscription checks

5. **Search Capabilities:**
   - Search by: Student name, admission number, academic year
   - Filters: month, year, academic_year, paid status, student ID

6. **Ordering Options:**
   - Default: `-year,-month` (newest first)
   - Available: `year`, `-year`, `month`, `-month`, `paid_on`, `-paid_on`

7. **Fee Components:**
   - Stored as JSON object
   - Can include: tuition, transport, library, sports, lab, exam, etc.
   - Flexible structure for different fee types
