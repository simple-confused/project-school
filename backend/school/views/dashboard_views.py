import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q, Sum
from django.utils import timezone
from datetime import timedelta

from ..models import (
    School, Student, Staff, FeeRecord, 
    SalaryRecord, Attendance, ClassRoom
)
from ..permissions import (
    IsSuperUser, IsSchoolAdmin, 
    IsStaffUser, IsStudentUser, IsSubscriptionActive
)
from ..serializers import SchoolSerializer

# Initialize logger
logger = logging.getLogger('school.api')


class SuperUserDashboardView(APIView):
    """
    GET /api/v1/dashboard/superuser/
    Dashboard for superuser showing all schools and statistics.
    """
    permission_classes = [IsAuthenticated, IsSuperUser]
    
    def get(self, request):
        logger.info(
            f"Superuser dashboard accessed | User: {request.user.username} (ID: {request.user.id})"
        )
        
        # Get all schools
        schools = School.objects.all()
        
        # Statistics
        total_schools = schools.count()
        active_schools = schools.filter(active=True).count()
        inactive_schools = total_schools - active_schools
        
        # Schools with expired subscription
        today = timezone.now().date()
        expired_schools = schools.filter(
            Q(subscription_end__lt=today) | Q(subscription_end__isnull=True),
            active=True
        ).count()
        
        # Schools expiring soon (within 7 days)
        expiring_soon = schools.filter(
            subscription_end__gte=today,
            subscription_end__lte=today + timedelta(days=7),
            active=True
        ).count()
        
        # Total revenue
        total_revenue = schools.aggregate(
            total=Sum('payment_amount')
        )['total'] or 0
        
        # Recent schools (last 10)
        recent_schools = SchoolSerializer(
            schools.order_by('-created_at')[:10],
            many=True
        ).data
        
        # Schools needing attention (inactive or expiring)
        attention_schools = schools.filter(
            Q(active=False) | Q(subscription_end__lte=today + timedelta(days=7))
        ).order_by('subscription_end')[:10]
        
        return Response({
            'role': 'superuser',
            'statistics': {
                'total_schools': total_schools,
                'active_schools': active_schools,
                'inactive_schools': inactive_schools,
                'expired_schools': expired_schools,
                'expiring_soon': expiring_soon,
                'total_revenue': float(total_revenue),
            },
            'recent_schools': recent_schools,
            'attention_required': SchoolSerializer(attention_schools, many=True).data,
        }, status=status.HTTP_200_OK)


class SchoolAdminDashboardView(APIView):
    """
    GET /api/v1/dashboard/school-admin/
    Dashboard for school_admin showing their school statistics.
    Note: Subscription check removed to allow viewing dashboard even when expired.
    Frontend should show subscription warning overlay.
    """
    permission_classes = [IsAuthenticated, IsSchoolAdmin]
    
    def get(self, request):
        school = request.user.school
        
        if not school:
            logger.warning(
                f"School admin dashboard access attempt without school | User: {request.user.username} (ID: {request.user.id})"
            )
            return Response({
                'error': 'No school associated with this account'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        logger.info(
            f"School admin dashboard accessed | User: {request.user.username} | School: {school.name} (ID: {school.id})"
        )
        
        # Student statistics
        total_students = Student.objects.filter(school=school).count()
        active_students = Student.objects.filter(
            school=school,
            enrollment_status='active'
        ).count()
        inactive_students = total_students - active_students
        
        # Staff statistics
        total_staff = Staff.objects.filter(school=school).count()
        active_staff = Staff.objects.filter(
            school=school,
            employment_status='active'
        ).count()
        
        # Fee statistics (current month)
        today = timezone.now()
        current_month_fees = FeeRecord.objects.filter(
            school=school,
            month=today.month,
            year=today.year
        )
        total_fees_current_month = current_month_fees.aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        paid_fees = current_month_fees.filter(paid=True).aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        pending_fees = total_fees_current_month - paid_fees
        
        # Fee record counts (current month)
        paid_fee_count = current_month_fees.filter(paid=True).count()
        unpaid_fee_count = current_month_fees.filter(paid=False).count()
        total_fee_count = current_month_fees.count()
        
        # Salary statistics (current month)
        current_month_salaries = SalaryRecord.objects.filter(
            school=school,
            month=today.month,
            year=today.year
        )
        total_salary_current_month = current_month_salaries.aggregate(
            total=Sum('net_salary')
        )['total'] or 0
        paid_salaries = current_month_salaries.filter(paid=True).count()
        pending_salaries = current_month_salaries.filter(paid=False).count()
        
        # Attendance statistics (today)
        today_attendance = Attendance.objects.filter(
            school=school,
            date=today.date()
        )
        present_today = today_attendance.filter(status='present').count()
        absent_today = today_attendance.filter(status='absent').count()
        
        # Classroom statistics
        total_classrooms = ClassRoom.objects.filter(school=school).count()
        
        # Recent activities (last 5 students enrolled)
        recent_students = Student.objects.filter(
            school=school
        ).order_by('-created_at')[:5].values(
            'id', 'admission_no', 'first_name', 'last_name', 'created_at'
        )
        
        return Response({
            'role': 'school_admin',
            'school': {
                'id': school.id,
                'name': school.name,
                'subscription_active': school.is_subscription_active,
                'subscription_end': school.subscription_end,
                'days_until_expiry': school.days_until_expiry,
            },
            'statistics': {
                'students': {
                    'total': total_students,
                    'active': active_students,
                    'inactive': inactive_students,
                },
                'staff': {
                    'total': total_staff,
                    'active': active_staff,
                },
                'classrooms': {
                    'total': total_classrooms,
                },
                'fees_current_month': {
                    'total': float(total_fees_current_month),
                    'paid': float(paid_fees),
                    'pending': float(pending_fees),
                    'total_count': total_fee_count,
                    'paid_count': paid_fee_count,
                    'unpaid_count': unpaid_fee_count,
                },
                'salary_current_month': {
                    'total': float(total_salary_current_month),
                    'paid_count': paid_salaries,
                    'pending_count': pending_salaries,
                },
                'attendance_today': {
                    'present': present_today,
                    'absent': absent_today,
                    'total_staff': active_staff,
                },
            },
            'recent_students': list(recent_students),
        }, status=status.HTTP_200_OK)


class StaffDashboardView(APIView):
    """
    GET /api/v1/dashboard/staff/
    Dashboard for staff showing their salary records and attendance.
    Note: Subscription check removed to allow viewing dashboard even when expired.
    Frontend should show subscription warning overlay.
    """
    permission_classes = [IsAuthenticated, IsStaffUser]
    
    def get(self, request):
        if not request.user.linked_staff:
            logger.warning(
                f"Staff dashboard access attempt without linked staff | User: {request.user.username} (ID: {request.user.id})"
            )
            return Response({
                'error': 'No staff record linked to this account'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        staff = request.user.linked_staff
        logger.info(
            f"Staff dashboard accessed | User: {request.user.username} | Staff: {staff.name} (ID: {staff.id}) | School: {staff.school.name}"
        )
        today = timezone.now()
        
        # Salary records (last 6 months)
        salary_records = SalaryRecord.objects.filter(
            staff=staff
        ).order_by('-year', '-month')[:6].values(
            'id', 'month', 'year', 'base_salary', 'net_salary',
            'paid', 'paid_on', 'payment_mode'
        )
        
        # Current month salary
        current_month_salary = SalaryRecord.objects.filter(
            staff=staff,
            month=today.month,
            year=today.year
        ).first()
        
        # Attendance statistics (current month)
        current_month_attendance = Attendance.objects.filter(
            staff=staff,
            date__month=today.month,
            date__year=today.year
        )
        attendance_summary = {
            'total_days': current_month_attendance.count(),
            'present': current_month_attendance.filter(status='present').count(),
            'absent': current_month_attendance.filter(status='absent').count(),
            'leave': current_month_attendance.filter(status='leave').count(),
            'half_day': current_month_attendance.filter(status='half_day').count(),
            'overtime': current_month_attendance.filter(status='overtime').count(),
        }
        
        # Recent attendance (last 10 days)
        recent_attendance = Attendance.objects.filter(
            staff=staff
        ).order_by('-date')[:10].values(
            'id', 'date', 'status', 'hours_worked', 'notes'
        )
        
        return Response({
            'role': 'staff',
            'staff': {
                'id': staff.id,
                'name': staff.name,
                'designation': staff.designation,
                'joining_date': staff.joining_date,
                'monthly_salary': float(staff.monthly_salary),
                'years_of_service': staff.years_of_service,
            },
            'school': {
                'id': request.user.school.id,
                'name': request.user.school.name,
                'subscription_active': request.user.school.is_subscription_active,
                'subscription_end': request.user.school.subscription_end,
            },
            'current_month_salary': {
                'id': current_month_salary.id if current_month_salary else None,
                'net_salary': float(current_month_salary.net_salary) if current_month_salary else 0,
                'paid': current_month_salary.paid if current_month_salary else False,
            } if current_month_salary else None,
            'salary_records': list(salary_records),
            'attendance_summary': attendance_summary,
            'recent_attendance': list(recent_attendance),
        }, status=status.HTTP_200_OK)


class StudentDashboardView(APIView):
    """
    GET /api/v1/dashboard/student/
    Dashboard for student showing their fee records and class info.
    Note: Subscription check removed to allow viewing dashboard even when expired.
    Frontend should show subscription warning overlay.
    """
    permission_classes = [IsAuthenticated, IsStudentUser]
    
    def get(self, request):
        if not request.user.linked_student:
            logger.warning(
                f"Student dashboard access attempt without linked student | User: {request.user.username} (ID: {request.user.id})"
            )
            return Response({
                'error': 'No student record linked to this account'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        student = request.user.linked_student
        logger.info(
            f"Student dashboard accessed | User: {request.user.username} | Student: {student.full_name} (ID: {student.id}) | School: {student.school.name}"
        )
        today = timezone.now()
        
        # Fee records statistics
        total_fee_records = FeeRecord.objects.filter(student=student).count()
        paid_fee_records = FeeRecord.objects.filter(student=student, paid=True).count()
        unpaid_fee_records = FeeRecord.objects.filter(student=student, paid=False).count()
        
        # Fee records (last 6 months) for display
        fee_records = FeeRecord.objects.filter(
            student=student
        ).order_by('-year', '-month')[:6].values(
            'id', 'month', 'year', 'total_amount', 'late_fee',
            'discount', 'paid', 'paid_on', 'payment_mode', 'academic_year'
        )
        
        # Recent fee records with more details
        recent_fee_records = FeeRecord.objects.filter(
            student=student
        ).select_related('school').order_by('-year', '-month')[:6]
        
        from school.serializers.model_serializers import FeeRecordSerializer
        recent_fee_records_data = FeeRecordSerializer(recent_fee_records, many=True).data
        
        # Current month fee
        current_month_fee = FeeRecord.objects.filter(
            student=student,
            month=today.month,
            year=today.year
        ).first()
        
        # Calculate total pending fees (unpaid amount)
        pending_fees = FeeRecord.objects.filter(
            student=student,
            paid=False
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        total_unpaid_amount = float(pending_fees)
        
        # Calculate final amount for current month
        current_fee_amount = None
        if current_month_fee:
            current_fee_amount = (
                current_month_fee.total_amount +
                current_month_fee.late_fee -
                current_month_fee.discount
            )
        
        return Response({
            'role': 'student',
            'student': {
                'id': student.id,
                'admission_no': student.admission_no,
                'name': student.full_name,
                'classroom': student.classroom.id if student.classroom else None,
                'classroom_name': f"{student.classroom.name} - {student.classroom.section}" if student.classroom else None,
                'class': student.classroom.name if student.classroom else None,
                'section': student.classroom.section if student.classroom else None,
                'enrollment_status': student.enrollment_status,
            },
            'school': {
                'id': request.user.school.id,
                'name': request.user.school.name,
                'subscription_active': request.user.school.is_subscription_active,
                'subscription_end': request.user.school.subscription_end,
            },
            'total_fee_records': total_fee_records,
            'paid_fee_records': paid_fee_records,
            'unpaid_fee_records': unpaid_fee_records,
            'total_unpaid_amount': str(total_unpaid_amount),
            'current_month_fee': {
                'id': current_month_fee.id if current_month_fee else None,
                'total_amount': float(current_fee_amount) if current_fee_amount else 0,
                'paid': current_month_fee.paid if current_month_fee else False,
            } if current_month_fee else None,
            'total_pending_fees': float(pending_fees),
            'recent_fee_records': recent_fee_records_data,
            'fee_records': list(fee_records),  # Keep for backward compatibility
        }, status=status.HTTP_200_OK)
