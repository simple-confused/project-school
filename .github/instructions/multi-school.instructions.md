🏗️ Project Overview

You are helping me build a Multi-School Management System using Django REST Framework (backend) and Next.js App Router (frontend).

The system must have the following hierarchy and scope rules:

**Superuser**: 
- Can view all schools in a dedicated dashboard
- Create/update/delete schools via both Django admin panel and registration process
- Manually start/stop subscriptions (sets start and end date)
- Full access to Django admin panel for overall management
- View subscription status and manage inactive schools

**Schools**: 
- Each school can only see and manage its own data — students, staff, classes, fee records, salary records, and attendance
- Role: `school_admin` - Full management of their school's data
- After subscription expires, prompted to contact superuser for renewal (cannot access features)

**Staff**: 
- Belong to a specific school
- Have login credentials (view-only access)
- Can view and download their salary slips

**Students**: 
- Belong to a specific school
- Have login credentials (view-only access)
- Can view and download their fee receipts

**Auth**: JWT-based authentication.

**Subscription Check**: 
- Schools start as inactive (no trial period)
- After subscription expires, school is blocked and prompted to contact superuser
- Renewal managed from superuser dashboard
- Payment tracking managed manually

**Data Isolation**: Shared database with strict filtering by school.

⚙️ Backend (Django REST Framework)

Main stack:

Django + DRF

djangorestframework-simplejwt for authentication

PostgreSQL

Permissions & middleware for school scoping

Models:

**School** → name, mobile, created_at, subscription_start, subscription_end, active, payment_amount, last_payment_date

**User (custom)** → username, password, school (nullable for superuser), role (superuser, school_admin, staff, student), linked_staff (FK to Staff, nullable), linked_student (FK to Student, nullable)

**ClassRoom** → school, name (e.g., "Class 10-A", "Class 10-B"), section, created_at
- Note: Each class-section combination is a separate ClassRoom entry

**Student** → 
- school, classroom (FK)
- admission_no, first_name, last_name, dob, gender
- mobile, address, parent_guardian_name, parent_guardian_contact
- enrollment_status (active/inactive)
- created_at, updated_at

**Staff** → 
- school, name, designation, qualifications
- mobile, joining_date, employment_status (active/resigned)
- monthly_salary, bank_account_no, bank_name, ifsc_code
- created_at, updated_at

**FeeRecord** → 
- school, student, month, year, academic_year
- total_amount, paid(bool), paid_on, payment_mode
- fee_components (JSON): {tuition: X, transport: Y, library: Z, etc.}
- late_fee, discount, notes
- created_at, updated_at

**SalaryRecord** → 
- school, staff, month, year
- base_salary, allowances (JSON), deductions (JSON), bonuses
- net_salary (calculated), paid(bool), paid_on, payment_mode
- notes, created_at, updated_at

**Attendance** → 
- school, staff, date, status (present/absent/leave/half_day/overtime)
- hours_worked (for overtime calculation)
- notes, created_at, updated_at

Auth & permissions:

Registration endpoint: /api/v1/auth/register-school/ → creates school (inactive by default) + school_admin user

JWT login endpoint: /api/v1/auth/token/

Django's built-in password reset (email-based)

Middleware/Permission class to check if school subscription is active

Role-based permissions:
- superuser: Full access to all schools and Django admin
- school_admin: Full CRUD on their school's data (students, staff, fees, salary, attendance)
- staff: Read-only access to their own salary records
- student: Read-only access to their own fee records

CRUD APIs using DRF ViewSets

All queries must be filtered by request.user.school (except for superuser)

Special APIs (for Superuser):

/api/v1/schools/ (list & manage all schools)

/api/v1/schools/{id}/start-subscription/ (sets subscription_start, subscription_end, marks active=True)

/api/v1/schools/{id}/end-subscription/ (marks active=False)

/api/v1/subscriptions/ (view all subscriptions, payment history)

Code generation goals for Copilot:

Generate Django models, serializers, and viewsets following above schema.

Each perform_create method must auto-assign school=request.user.school if user is not superuser.

Add SubscriptionActive permission on write actions.

Include admin registration for all models.

💻 Frontend (Next.js App Router)

Tech stack:

Next.js (App Router)

TypeScript

Tailwind CSS + Shadcn UI

JWT stored in cookies (httpOnly)

Axios or fetch with bearer token

SWR or React Query for data fetching

Routes & Pages:

/ (landing page)
/login (all users)
/register (school registration)
/dashboard (role-based redirect)

**School Admin Dashboard:**
/dashboard/students (CRUD operations)
/dashboard/staff (CRUD operations)
/dashboard/fees (manage fee records)
/dashboard/salary (manage salary records)
/dashboard/attendance (mark staff attendance)

**Staff Dashboard:**
/dashboard/staff/salary (view & download own salary slips)

**Student Dashboard:**
/dashboard/student/fees (view & download own fee receipts)

**Superuser Dashboard:**
/admin/schools (view all schools, manage subscriptions)
/admin/subscriptions (payment tracking, activate/deactivate schools)
Django Admin Panel: /admin/ (full system management)


Frontend goals for Copilot:

Build pages and forms for CRUD of students, staff, and fees.

Create reusable components: DataTable, AddModal, EditModal.

Create a hook useAuth() for login/logout and token refresh.

Protect dashboard routes via middleware checking JWT.

Show subscription status at top of dashboard (active or expired).

Make API services in /lib/api.ts using Axios with interceptors.

Handle all API calls via environment-based URLs (use NEXT_PUBLIC_API_URL).

**Mobile-First Design**: All UI components must be responsive and optimized for mobile devices first, then scale up for tablets and desktop.

**CSV Export**: Data tables should support CSV export functionality (Phase 3).

**PDF Reports**: Fee receipts and salary slips downloadable as PDF (Phase 2).

**Subscription Blocking**: When subscription expires, block all school features and show payment prompt to contact superuser.