"""
Attendance ViewSet for Multi-School Management System
Handles CRUD operations and custom actions for staff and student attendance records
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Count, Q
from datetime import datetime, timedelta
import logging

from school.models import Attendance, Staff, Student
from school.serializers import AttendanceSerializer
from school.permissions import IsSubscriptionActive
from school.pagination import StandardResultsSetPagination

# Configure logging
logger = logging.getLogger('api')
security_logger = logging.getLogger('security')


class AttendanceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing staff and student attendance records.
    
    Permissions:
    - Superuser: Can view and manage attendance for ALL schools
    - School Admin: Full CRUD on their own school's attendance records (both staff and students)
    - Staff: Read-only access to their own attendance records
    - Students: Read-only access to their own attendance records
    
    Features:
    - Auto-filter by school for non-superusers
    - Search by staff/student name
    - Filter by date, status, staff, student
    - Ordering by date (newest first)
    - Pagination (20 per page)
    - Prevent duplicate attendance (same staff/student, same date)
    - Custom actions: today, mark_bulk, monthly_summary, my_attendance
    """
    
    queryset = Attendance.objects.all().select_related('school', 'staff', 'student', 'student__classroom')
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['date', 'status', 'staff', 'student', 'school']
    search_fields = [
        'staff__name', 'staff__designation', 
        'student__first_name', 'student__last_name', 'student__admission_no',
        'notes'
    ]
    ordering_fields = ['date', 'status', 'hours_worked', 'created_at']
    ordering = ['-date']  # Default: newest first
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """
        Filter queryset based on user role:
        - Superuser: All attendance records
        - School Admin: Only their school's attendance records (staff + students)
        - Staff: Only their own attendance records
        - Student: Only their own attendance records
        """
        user = self.request.user
        
        if user.is_superuser:
            logger.info(f"Superuser {user.username} accessing all attendance records")
            return Attendance.objects.all().select_related('school', 'staff', 'student', 'student__classroom')
        
        # School Admin: Only their school's records (both staff and students)
        if user.role == 'school_admin' and user.school:
            logger.info(f"School Admin {user.username} accessing attendance records for school {user.school.name}")
            return Attendance.objects.filter(school=user.school).select_related('school', 'staff', 'student', 'student__classroom')
        
        # Staff: Only their own records
        if user.role == 'staff' and hasattr(user, 'linked_staff') and user.linked_staff:
            logger.info(f"Staff {user.username} accessing own attendance records")
            return Attendance.objects.filter(staff=user.linked_staff).select_related('school', 'staff')
        
        # Student: Only their own records
        if user.role == 'student' and hasattr(user, 'linked_student') and user.linked_student:
            logger.info(f"Student {user.username} accessing own attendance records")
            return Attendance.objects.filter(student=user.linked_student).select_related('school', 'student', 'student__classroom')
        
        # Default: Empty queryset
        logger.warning(f"User {user.username} with role {user.role} has no access to attendance records")
        return Attendance.objects.none()
    
    def get_permissions(self):
        """
        Set permissions based on action:
        - list, retrieve, today, monthly_summary, my_attendance: Staff can view own records
        - create, update, partial_update, destroy, mark_bulk: Only School Admin and Superuser
        """
        if self.action in ['list', 'retrieve', 'today', 'monthly_summary', 'my_attendance']:
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        else:
            # For write operations, require School Admin or Superuser
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
            # Additional check will be done in methods
        
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        """Auto-assign school from authenticated user (non-superuser)"""
        user = self.request.user
        
        if user.is_superuser:
            # Superuser must provide school in request
            logger.info(f"Superuser {user.username} creating attendance record")
            serializer.save()
        else:
            # School Admin: Auto-assign school
            logger.info(f"School Admin {user.username} creating attendance record for school {user.school.name}")
            serializer.save(school=user.school)
    
    def create(self, request, *args, **kwargs):
        """Create attendance record with duplicate prevention and logging"""
        user = request.user
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to create attendance record")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        logger.info(f"Creating attendance record - User: {user.username}")
        
        # Check for duplicate attendance
        staff_id = request.data.get('staff')
        student_id = request.data.get('student')
        date = request.data.get('date', timezone.now().date())
        
        school = user.school if not user.is_superuser else request.data.get('school')
        
        # Check for duplicate staff attendance
        if staff_id and date:
            existing = Attendance.objects.filter(
                school=school if isinstance(school, int) else school,
                staff_id=staff_id,
                date=date
            ).first()
            
            if existing:
                logger.warning(
                    f"Duplicate attendance attempt - Staff ID: {staff_id}, Date: {date}, "
                    f"User: {user.username}"
                )
                return Response(
                    {'error': f'Attendance for this staff member on {date} already exists.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Check for duplicate student attendance
        if student_id and date:
            existing = Attendance.objects.filter(
                school=school if isinstance(school, int) else school,
                student_id=student_id,
                date=date
            ).first()
            
            if existing:
                logger.warning(
                    f"Duplicate attendance attempt - Student ID: {student_id}, Date: {date}, "
                    f"User: {user.username}"
                )
                return Response(
                    {'error': f'Attendance for this student on {date} already exists.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        response = super().create(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_201_CREATED:
            attendance = Attendance.objects.get(pk=response.data['id'])
            person_name = attendance.staff.name if attendance.staff else f"{attendance.student.first_name} {attendance.student.last_name}"
            person_type = "Staff" if attendance.staff else "Student"
            
            logger.info(
                f"Attendance record created successfully - ID: {attendance.id}, "
                f"{person_type}: {person_name}, Date: {attendance.date}, Status: {attendance.status}"
            )
            security_logger.info(
                f"ATTENDANCE_CREATED - User: {user.username}, "
                f"{person_type}: {person_name}, Date: {attendance.date}, Status: {attendance.status}"
            )
        
        return response
    
    def update(self, request, *args, **kwargs):
        """Update attendance record with logging"""
        user = request.user
        instance = self.get_object()
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to update attendance record")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        person_name = instance.staff.name if instance.staff else f"{instance.student.first_name} {instance.student.last_name}"
        person_type = "Staff" if instance.staff else "Student"
        
        logger.info(
            f"Updating attendance record - ID: {instance.id}, {person_type}: {person_name}, "
            f"Date: {instance.date}, User: {user.username}"
        )
        
        response = super().update(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_200_OK:
            logger.info(f"Attendance record {instance.id} updated successfully")
            security_logger.info(
                f"ATTENDANCE_UPDATED - User: {user.username}, "
                f"Record ID: {instance.id}, {person_type}: {person_name}, Date: {instance.date}"
            )
        
        return response
    
    def destroy(self, request, *args, **kwargs):
        """Delete attendance record with logging"""
        user = request.user
        instance = self.get_object()
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to delete attendance record")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        person_name = instance.staff.name if instance.staff else f"{instance.student.first_name} {instance.student.last_name}"
        person_type = "Staff" if instance.staff else "Student"
        record_date = instance.date
        record_id = instance.id
        
        logger.warning(
            f"Deleting attendance record - ID: {record_id}, {person_type}: {person_name}, "
            f"Date: {record_date}, User: {user.username}"
        )
        
        response = super().destroy(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_204_NO_CONTENT:
            logger.info(f"Attendance record {record_id} deleted successfully")
            security_logger.warning(
                f"ATTENDANCE_DELETED - User: {user.username}, "
                f"Record ID: {record_id}, {person_type}: {person_name}, Date: {record_date}"
            )
        
        return response
    
    @action(detail=False, methods=['get'], url_path='today')
    def today(self, request):
        """
        Get today's attendance records.
        URL: /attendance/today/
        """
        logger.info(f"Fetching today's attendance records - User: {request.user.username}")
        
        today_date = timezone.now().date()
        queryset = self.filter_queryset(self.get_queryset().filter(date=today_date))
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            logger.info(f"Returning {len(page)} today's attendance records (paginated)")
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        logger.info(f"Returning {queryset.count()} today's attendance records")
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], url_path='mark_bulk')
    def mark_bulk(self, request):
        """
        Mark attendance for multiple staff members at once.
        URL: /attendance/mark-bulk/
        
        Request Body:
        {
            "date": "2025-11-02",  # Optional: defaults to today
            "status": "present",   # Required: present, absent, leave, half_day, overtime
            "staff_ids": [1, 2, 3, 4],  # Required: List of staff IDs
            "hours_worked": 8,     # Optional: for overtime calculation
            "notes": "Regular attendance"  # Optional
        }
        """
        user = request.user
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted bulk attendance marking")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        logger.info(f"Bulk attendance marking - User: {user.username}")
        
        # Validate required fields
        staff_ids = request.data.get('staff_ids', [])
        status_value = request.data.get('status')
        
        if not staff_ids or not status_value:
            logger.warning("Missing staff_ids or status in bulk attendance request")
            return Response(
                {'error': 'staff_ids and status are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate status
        valid_statuses = ['present', 'absent', 'leave', 'half_day', 'overtime']
        if status_value not in valid_statuses:
            logger.warning(f"Invalid status '{status_value}' in bulk attendance request")
            return Response(
                {'error': f'Invalid status. Choose from: {", ".join(valid_statuses)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get date (default to today)
        date = request.data.get('date', timezone.now().date())
        hours_worked = request.data.get('hours_worked', 8)
        notes = request.data.get('notes', '')
        
        # Get school
        if user.is_superuser:
            school_id = request.data.get('school')
            if not school_id:
                logger.warning("Superuser did not provide school for bulk attendance")
                return Response(
                    {'error': 'school field is required for superuser.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            school = user.school if hasattr(user, 'school') else None
        else:
            school = user.school
        
        if not school:
            logger.error(f"User {user.username} has no associated school")
            return Response(
                {'error': 'No school associated with user.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Mark attendance for each staff
        created_records = []
        skipped_records = []
        
        for staff_id in staff_ids:
            # Check if staff exists
            try:
                staff = Staff.objects.get(id=staff_id, school=school)
            except Staff.DoesNotExist:
                logger.warning(f"Staff ID {staff_id} not found in school {school.name}")
                skipped_records.append({
                    'staff_id': staff_id,
                    'reason': 'Staff not found in this school'
                })
                continue
            
            # Check for duplicate
            existing = Attendance.objects.filter(
                school=school,
                staff=staff,
                date=date
            ).first()
            
            if existing:
                logger.info(f"Attendance already exists for {staff.name} on {date}, skipping")
                skipped_records.append({
                    'staff_id': staff_id,
                    'staff_name': staff.name,
                    'reason': 'Attendance already marked for this date'
                })
                continue
            
            # Create attendance record
            attendance = Attendance.objects.create(
                school=school,
                staff=staff,
                date=date,
                status=status_value,
                hours_worked=hours_worked if status_value == 'overtime' else 8,
                notes=notes
            )
            
            created_records.append({
                'id': attendance.id,
                'staff_id': staff.id,
                'staff_name': staff.name,
                'date': str(attendance.date),
                'status': attendance.status
            })
            
            logger.info(
                f"Attendance marked for {staff.name} - Date: {date}, Status: {status_value}"
            )
        
        logger.info(
            f"Bulk attendance marking completed - School: {school.name}, "
            f"Date: {date}, Created: {len(created_records)}, Skipped: {len(skipped_records)}"
        )
        security_logger.info(
            f"BULK_ATTENDANCE_MARKED - User: {user.username}, School: {school.name}, "
            f"Date: {date}, Count: {len(created_records)}"
        )
        
        return Response({
            'message': f'Bulk attendance marked successfully for {date}',
            'school': school.name,
            'date': str(date),
            'status': status_value,
            'created_count': len(created_records),
            'skipped_count': len(skipped_records),
            'created_records': created_records,
            'skipped_records': skipped_records
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'], url_path='monthly_summary')
    def monthly_summary(self, request):
        """
        Get monthly attendance summary with statistics.
        URL: /attendance/monthly_summary/?month=11&year=2025
        
        Query Parameters:
        - month (int, required): Month (1-12)
        - year (int, required): Year (e.g., 2025)
        - staff (int, optional): Filter by specific staff member
        """
        logger.info(f"Fetching monthly attendance summary - User: {request.user.username}")
        
        # Validate required parameters
        month = request.query_params.get('month')
        year = request.query_params.get('year')
        
        if not month or not year:
            logger.warning("Month or year not provided for monthly summary")
            return Response(
                {'error': 'month and year query parameters are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            month = int(month)
            year = int(year)
            if month < 1 or month > 12:
                raise ValueError
        except (ValueError, TypeError):
            logger.warning(f"Invalid month/year provided: {month}/{year}")
            return Response(
                {'error': 'Invalid month or year. Month must be between 1 and 12.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get queryset
        queryset = self.get_queryset().filter(
            date__month=month,
            date__year=year
        )
        
        # Optional: Filter by specific staff
        staff_id = request.query_params.get('staff')
        if staff_id:
            queryset = queryset.filter(staff_id=staff_id)
        
        # Calculate statistics
        total_records = queryset.count()
        present_count = queryset.filter(status='present').count()
        absent_count = queryset.filter(status='absent').count()
        leave_count = queryset.filter(status='leave').count()
        half_day_count = queryset.filter(status='half_day').count()
        overtime_count = queryset.filter(status='overtime').count()
        
        # Get staff-wise summary
        staff_summary = []
        staff_list = queryset.values('staff').distinct()
        
        for staff_data in staff_list:
            staff_id = staff_data['staff']
            staff_records = queryset.filter(staff_id=staff_id)
            staff = Staff.objects.get(id=staff_id)
            
            staff_summary.append({
                'staff_id': staff_id,
                'staff_name': staff.name,
                'total_days': staff_records.count(),
                'present': staff_records.filter(status='present').count(),
                'absent': staff_records.filter(status='absent').count(),
                'leave': staff_records.filter(status='leave').count(),
                'half_day': staff_records.filter(status='half_day').count(),
                'overtime': staff_records.filter(status='overtime').count(),
            })
        
        logger.info(
            f"Monthly summary generated - Month: {month}/{year}, "
            f"Total Records: {total_records}"
        )
        
        return Response({
            'month': month,
            'year': year,
            'total_records': total_records,
            'summary': {
                'present': present_count,
                'absent': absent_count,
                'leave': leave_count,
                'half_day': half_day_count,
                'overtime': overtime_count
            },
            'staff_wise_summary': staff_summary
        })
    
    @action(detail=False, methods=['get'], url_path='my-attendance')
    def my_attendance(self, request):
        """
        Get attendance records for the logged-in staff member or student.
        URL: /attendance/my_attendance/
        
        Accessible by staff users with linked_staff account and students with linked_student account.
        """
        user = request.user
        
        logger.info(f"Fetching my attendance records - User: {user.username}")
        
        # Check if user is staff or student
        if user.role not in ['staff', 'student']:
            logger.warning(f"Non-staff/student user {user.username} attempted to access my-attendance endpoint")
            return Response(
                {'error': 'Only staff members and students can access this endpoint.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Handle staff
        if user.role == 'staff':
            # Check if user has linked staff account
            if not hasattr(user, 'linked_staff') or not user.linked_staff:
                logger.error(f"Staff user {user.username} has no linked staff account")
                return Response(
                    {'error': 'No staff account linked to this user.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get staff's attendance records
            queryset = Attendance.objects.filter(
                staff=user.linked_staff
            ).select_related('school', 'staff').order_by('-date')
            
            person_name = user.linked_staff.name
        
        # Handle student
        elif user.role == 'student':
            # Check if user has linked student account
            if not hasattr(user, 'linked_student') or not user.linked_student:
                logger.error(f"Student user {user.username} has no linked student account")
                return Response(
                    {'error': 'No student account linked to this user.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get student's attendance records
            queryset = Attendance.objects.filter(
                student=user.linked_student
            ).select_related('school', 'student', 'student__classroom').order_by('-date')
            
            person_name = f"{user.linked_student.first_name} {user.linked_student.last_name}"
        
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            logger.info(
                f"Returning {len(page)} attendance records for {user.role} {person_name} (paginated)"
            )
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        logger.info(f"Returning {queryset.count()} attendance records for {user.role} {person_name}")
        return Response(serializer.data)
