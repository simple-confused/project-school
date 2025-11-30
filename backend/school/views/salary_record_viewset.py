"""
SalaryRecord ViewSet for Multi-School Management System
Handles CRUD operations and custom actions for salary records
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Q
from django.core.signing import Signer, BadSignature
from django.http import HttpResponse
from django.shortcuts import redirect
from django.conf import settings
import logging

from school.models import SalaryRecord, Staff
from school.serializers import SalaryRecordSerializer
from school.permissions import (
    IsSubscriptionActive,
    IsSuperUser,
    IsSchoolAdmin,
)
from school.pagination import StandardResultsSetPagination

# Configure logging
logger = logging.getLogger('api')
security_logger = logging.getLogger('security')


class SalaryRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing salary records.
    
    Permissions:
    - Superuser: Can view and manage salary records for ALL schools
    - School Admin: Full CRUD on their own school's salary records
    - Staff: Read-only access to their own salary records
    - Students: No access
    
    Features:
    - Auto-filter by school for non-superusers
    - Search by staff name, designation
    - Filter by month, year, paid status, staff
    - Ordering by date (newest first)
    - Pagination (20 per page)
    - Custom actions: unpaid, paid, mark_paid, my_salary, generate_monthly
    """
    
    queryset = SalaryRecord.objects.all().select_related('school', 'staff')
    serializer_class = SalaryRecordSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['month', 'year', 'paid', 'staff', 'payment_mode', 'school']
    search_fields = ['staff__name', 'staff__designation', 'notes']
    ordering_fields = ['year', 'month', 'paid_on', 'net_salary', 'created_at']
    ordering = ['-year', '-month']  # Default: newest first
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """
        Filter queryset based on user role:
        - Superuser: All salary records
        - School Admin: Only their school's salary records
        - Staff: Only their own salary records
        """
        user = self.request.user
        
        if user.is_superuser:
            logger.info(f"Superuser {user.username} accessing all salary records")
            return SalaryRecord.objects.all().select_related('school', 'staff')
        
        # School Admin: Only their school's records
        if user.role == 'school_admin' and user.school:
            logger.info(f"School Admin {user.username} accessing salary records for school {user.school.name}")
            return SalaryRecord.objects.filter(school=user.school).select_related('school', 'staff')
        
        # Staff: Only their own records
        if user.role == 'staff' and hasattr(user, 'linked_staff') and user.linked_staff:
            logger.info(f"Staff {user.username} accessing own salary records")
            return SalaryRecord.objects.filter(staff=user.linked_staff).select_related('school', 'staff')
        
        # Default: Empty queryset
        logger.warning(f"User {user.username} with role {user.role} has no access to salary records")
        return SalaryRecord.objects.none()
    
    def get_permissions(self):
        """
        Set permissions based on action:
        - download_pdf, get_data_by_token: Public access with token
        - list, retrieve, my_salary: Staff can view own records
        - create, update, partial_update, destroy, mark_paid, generate_monthly: Only School Admin and Superuser
        """
        if self.action in ['download_pdf', 'get_data_by_token']:
            # Public download with token - no authentication required
            return [AllowAny()]
        elif self.action in ['list', 'retrieve', 'my_salary', 'unpaid', 'paid']:
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        else:
            # For write operations, require School Admin or Superuser
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
            # Additional check will be done in get_queryset and perform_create
        
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        """Auto-assign school from authenticated user (non-superuser)"""
        user = self.request.user
        
        if user.is_superuser:
            # Superuser must provide school in request
            logger.info(f"Superuser {user.username} creating salary record")
            serializer.save()
        else:
            # School Admin: Auto-assign school
            logger.info(f"School Admin {user.username} creating salary record for school {user.school.name}")
            serializer.save(school=user.school)
    
    def create(self, request, *args, **kwargs):
        """Create salary record with logging"""
        user = request.user
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to create salary record")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        logger.info(f"Creating salary record - User: {user.username}")
        
        response = super().create(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_201_CREATED:
            salary_record = SalaryRecord.objects.get(pk=response.data['id'])
            logger.info(
                f"Salary record created successfully - ID: {salary_record.id}, "
                f"Staff: {salary_record.staff.name}, Month: {salary_record.month}/{salary_record.year}, "
                f"Net Salary: {salary_record.net_salary}"
            )
            security_logger.info(
                f"SALARY_RECORD_CREATED - User: {user.username}, "
                f"Staff: {salary_record.staff.name}, Amount: {salary_record.net_salary}"
            )
        
        return response
    
    def update(self, request, *args, **kwargs):
        """Update salary record with logging"""
        user = request.user
        instance = self.get_object()
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to update salary record")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        logger.info(
            f"Updating salary record - ID: {instance.id}, Staff: {instance.staff.name}, "
            f"User: {user.username}"
        )
        
        response = super().update(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_200_OK:
            logger.info(f"Salary record {instance.id} updated successfully")
            security_logger.info(
                f"SALARY_RECORD_UPDATED - User: {user.username}, "
                f"Record ID: {instance.id}, Staff: {instance.staff.name}"
            )
        
        return response
    
    def destroy(self, request, *args, **kwargs):
        """Delete salary record with logging"""
        user = request.user
        instance = self.get_object()
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to delete salary record")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        staff_name = instance.staff.name
        record_id = instance.id
        
        logger.warning(
            f"Deleting salary record - ID: {record_id}, Staff: {staff_name}, "
            f"User: {user.username}"
        )
        
        response = super().destroy(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_204_NO_CONTENT:
            logger.info(f"Salary record {record_id} deleted successfully")
            security_logger.warning(
                f"SALARY_RECORD_DELETED - User: {user.username}, "
                f"Record ID: {record_id}, Staff: {staff_name}"
            )
        
        return response
    
    @action(detail=False, methods=['get'], url_path='unpaid')
    def unpaid(self, request):
        """
        Get all unpaid salary records.
        URL: /salary-records/unpaid/
        """
        logger.info(f"Fetching unpaid salary records - User: {request.user.username}")
        
        queryset = self.filter_queryset(self.get_queryset().filter(paid=False))
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            logger.info(f"Returning {len(page)} unpaid salary records (paginated)")
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        logger.info(f"Returning {queryset.count()} unpaid salary records")
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='paid')
    def paid(self, request):
        """
        Get all paid salary records.
        URL: /salary-records/paid/
        """
        logger.info(f"Fetching paid salary records - User: {request.user.username}")
        
        queryset = self.filter_queryset(self.get_queryset().filter(paid=True))
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            logger.info(f"Returning {len(page)} paid salary records (paginated)")
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        logger.info(f"Returning {queryset.count()} paid salary records")
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], url_path='mark_paid')
    def mark_paid(self, request, pk=None):
        """
        Mark a salary record as paid.
        URL: /salary-records/{id}/mark_paid/
        
        Request Body:
        {
            "payment_mode": "cash",  # Required: cash, online, cheque, card, bank_transfer
            "paid_on": "2025-11-02",  # Optional: defaults to today
            "notes": "Transaction #: 123456"  # Optional: for transaction details
        }
        """
        user = request.user
        salary_record = self.get_object()
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to mark salary as paid")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        logger.info(
            f"Marking salary as paid - Record ID: {salary_record.id}, "
            f"Staff: {salary_record.staff.name}, User: {user.username}"
        )
        
        # Check if already paid
        if salary_record.paid:
            logger.warning(f"Salary record {salary_record.id} is already marked as paid")
            return Response(
                {'error': 'This salary is already marked as paid.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate payment_mode
        payment_mode = request.data.get('payment_mode')
        if not payment_mode:
            logger.warning(f"Payment mode not provided for salary record {salary_record.id}")
            return Response(
                {'error': 'payment_mode is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Use the same choices as defined in the model
        valid_modes = ['cash', 'online', 'cheque', 'card', 'bank_transfer']
        if payment_mode not in valid_modes:
            logger.warning(f"Invalid payment mode '{payment_mode}' for salary record {salary_record.id}")
            return Response(
                {'error': f'Invalid payment_mode. Choose from: {", ".join(valid_modes)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get paid_on date (default to today)
        paid_on = request.data.get('paid_on', timezone.now().date())
        notes = request.data.get('notes', '')
        
        # Update salary record
        salary_record.paid = True
        salary_record.paid_on = paid_on
        salary_record.payment_mode = payment_mode
        
        # Update notes if provided
        if notes:
            salary_record.notes = notes
        
        salary_record.save()
        
        logger.info(
            f"Salary marked as paid successfully - Record ID: {salary_record.id}, "
            f"Staff: {salary_record.staff.name}, Amount: {salary_record.net_salary}, "
            f"Payment Mode: {payment_mode}"
        )
        security_logger.info(
            f"SALARY_PAID - User: {request.user.username}, Record ID: {salary_record.id}, "
            f"Staff: {salary_record.staff.name}, Amount: {salary_record.net_salary}, "
            f"Mode: {payment_mode}"
        )
        
        serializer = self.get_serializer(salary_record)
        return Response({
            'message': 'Salary marked as paid successfully',
            'salary_record': serializer.data
        })
    
    @action(detail=False, methods=['get'], url_path='my-salary')
    def my_salary(self, request):
        """
        Get salary records for the logged-in staff member.
        URL: /salary-records/my-salary/

        Only accessible by staff users with linked_staff account.
        """
        user = request.user
        
        logger.info(f"Fetching my salary records - User: {user.username}")
        
        # Check if user is staff
        if user.role != 'staff':
            logger.warning(f"Non-staff user {user.username} attempted to access my-salary endpoint")
            return Response(
                {'error': 'Only staff members can access this endpoint.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if user has linked staff account
        if not hasattr(user, 'linked_staff') or not user.linked_staff:
            logger.error(f"Staff user {user.username} has no linked staff account")
            return Response(
                {'error': 'No staff account linked to this user.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get staff's salary records
        queryset = SalaryRecord.objects.filter(
            staff=user.linked_staff
        ).select_related('school', 'staff').order_by('-year', '-month')
        
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            logger.info(
                f"Returning {len(page)} salary records for staff {user.linked_staff.name} (paginated)"
            )
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        logger.info(f"Returning {queryset.count()} salary records for staff {user.linked_staff.name}")
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], url_path='generate-monthly')
    def generate_monthly(self, request):
        """
        Generate salary records for all active staff for a specific month and year.
        URL: /salary-records/generate-monthly/

        Request Body:
        {
            "month": 11,
            "year": 2025,
            "allowances": {"hra": 5000, "da": 3000},  # Optional
            "deductions": {"pf": 2000, "tax": 1000},  # Optional
            "bonuses": 0  # Optional
        }
        
        Only accessible by School Admin and Superuser.
        """
        user = request.user
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to generate monthly salaries")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        logger.info(f"Generating monthly salary records - User: {user.username}")
        
        # Validate required fields
        month = request.data.get('month')
        year = request.data.get('year')
        
        if not month or not year:
            logger.warning("Month or year not provided for salary generation")
            return Response(
                {'error': 'month and year are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate month (1-12)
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
        
        # Get school
        if user.is_superuser:
            school_id = request.data.get('school')
            if not school_id:
                logger.warning("Superuser did not provide school for salary generation")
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
        
        # Get all active staff for the school
        active_staff = Staff.objects.filter(
            school=school,
            employment_status='active'
        )
        
        if not active_staff.exists():
            logger.warning(f"No active staff found for school {school.name}")
            return Response(
                {'error': 'No active staff found for this school.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get optional fields
        allowances = request.data.get('allowances', {})
        deductions = request.data.get('deductions', {})
        bonuses = request.data.get('bonuses', 0)
        
        # Generate salary records
        created_records = []
        skipped_records = []
        
        for staff in active_staff:
            # Check if salary record already exists
            existing_record = SalaryRecord.objects.filter(
                school=school,
                staff=staff,
                month=month,
                year=year
            ).first()
            
            if existing_record:
                logger.info(
                    f"Salary record already exists for {staff.name} - {month}/{year}, skipping"
                )
                skipped_records.append({
                    'staff_id': staff.id,
                    'staff_name': staff.name,
                    'reason': 'Record already exists'
                })
                continue
            
            # Create salary record
            salary_record = SalaryRecord.objects.create(
                school=school,
                staff=staff,
                month=month,
                year=year,
                base_salary=staff.monthly_salary,
                allowances=allowances,
                deductions=deductions,
                bonuses=bonuses,
                paid=False,
                notes=f"Auto-generated salary for {month}/{year}"
            )
            
            created_records.append({
                'id': salary_record.id,
                'staff_id': staff.id,
                'staff_name': staff.name,
                'base_salary': str(salary_record.base_salary),
                'net_salary': str(salary_record.net_salary)
            })
            
            logger.info(
                f"Salary record created for {staff.name} - Month: {month}/{year}, "
                f"Net Salary: {salary_record.net_salary}"
            )
        
        logger.info(
            f"Monthly salary generation completed - School: {school.name}, "
            f"Month: {month}/{year}, Created: {len(created_records)}, Skipped: {len(skipped_records)}"
        )
        security_logger.info(
            f"BULK_SALARY_GENERATED - User: {user.username}, School: {school.name}, "
            f"Month: {month}/{year}, Count: {len(created_records)}"
        )
        
        return Response({
            'message': f'Salary records generated successfully for {month}/{year}',
            'school': school.name,
            'month': month,
            'year': year,
            'created_count': len(created_records),
            'skipped_count': len(skipped_records),
            'created_records': created_records,
            'skipped_records': skipped_records
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, IsSubscriptionActive])
    def download_link(self, request, pk=None):
        """
        GET /api/v1/school/salary-records/{id}/download_link/
        
        Generate a shareable download link for the salary slip.
        Returns a signed token that can be used to download the PDF without authentication.
        """
        salary_record = self.get_object()
        
        # Create signed token with salary record ID
        signer = Signer()
        token = signer.sign(f"salary_{salary_record.id}")
        
        # Generate download URL
        download_url = request.build_absolute_uri(
            f"/api/v1/school/salary-records/download/{token}/"
        )
        # Ensure HTTPS in production
        download_url = download_url.replace('http://', 'https://')
        
        logger.info(
            f"Download link generated | Salary ID: {salary_record.id} | "
            f"Staff: {salary_record.staff.name} | By: {request.user.username}"
        )
        
        return Response({
            'download_url': download_url,
            'token': token,
            'expires_in': '24 hours',
            'staff_name': salary_record.staff.name,
            'month': salary_record.month,
            'year': salary_record.year
        })

    @action(detail=False, methods=['get'], permission_classes=[AllowAny], url_path='download/(?P<token>[^/.]+)')
    def download_pdf(self, request, token=None):
        """
        GET /api/v1/school/salary-records/download/{token}/
        
        Download salary slip PDF using a signed token (no authentication required).
        This endpoint redirects to the frontend download page.
        """
        try:
            # Verify and extract salary record ID from token
            signer = Signer()
            unsigned_value = signer.unsign(token)
            
            # Extract ID from "salary_{id}" format
            if not unsigned_value.startswith('salary_'):
                return HttpResponse('Invalid token format', status=400)
            
            salary_id = int(unsigned_value.split('_')[1])
            
            # Verify the salary record exists
            salary_record = SalaryRecord.objects.select_related('staff', 'school').get(id=salary_id)
            
            logger.info(
                f"Salary slip download redirect | Salary ID: {salary_record.id} | "
                f"Staff: {salary_record.staff.name}"
            )
            
            # Redirect to frontend download page using FRONTEND_URL from settings
            frontend_url = f"{settings.FRONTEND_URL}/download/salary/{salary_id}?token={token}"
            
            return redirect(frontend_url)
            
        except (BadSignature, ValueError, SalaryRecord.DoesNotExist) as e:
            logger.warning(f"Invalid download attempt | Token: {token[:20]}... | Error: {str(e)}")
            return HttpResponse('Invalid or expired link', status=400)
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny], url_path='data/(?P<token>[^/.]+)')
    def get_data_by_token(self, request, token=None):
        """
        GET /api/v1/school/salary-records/data/{token}/
        
        Get salary record data using a signed token (no authentication required).
        This is called by the frontend download page to fetch data.
        """
        try:
            # Verify and extract salary record ID from token
            signer = Signer()
            unsigned_value = signer.unsign(token)
            
            # Extract ID from "salary_{id}" format
            if not unsigned_value.startswith('salary_'):
                return Response({'error': 'Invalid token format'}, status=400)
            
            salary_id = int(unsigned_value.split('_')[1])
            salary_record = SalaryRecord.objects.select_related('staff', 'school').get(id=salary_id)
            
            logger.info(
                f"Salary data fetched via token | Salary ID: {salary_record.id} | "
                f"Staff: {salary_record.staff.name}"
            )
            
            # Return JSON with salary record data for PDF generation
            return Response({
                'id': salary_record.id,
                'staff': {
                    'name': salary_record.staff.name,
                    'designation': salary_record.staff.designation,
                    'employee_id': str(salary_record.staff.id),
                    'bank_account_no': salary_record.staff.bank_account_no or ''
                },
                'school': {
                    'name': salary_record.school.name,
                    'email': salary_record.school.email or '',
                    'mobile': salary_record.school.mobile or '',
                    'logo_url': request.build_absolute_uri(salary_record.school.logo.url).replace('http://', 'https://') if salary_record.school.logo else None
                },
                'month': salary_record.month,
                'year': salary_record.year,
                'base_salary': str(salary_record.base_salary),
                'allowances': salary_record.allowances,
                'deductions': salary_record.deductions,
                'bonuses': str(salary_record.bonuses),
                'net_salary': str(salary_record.net_salary),
                'paid': salary_record.paid,
                'paid_on': salary_record.paid_on.isoformat() if salary_record.paid_on else None,
                'payment_mode': salary_record.payment_mode,
                'notes': salary_record.notes
            })
            
        except (BadSignature, ValueError, SalaryRecord.DoesNotExist) as e:
            logger.warning(f"Invalid data fetch attempt | Token: {token[:20]}... | Error: {str(e)}")
            return Response({'error': 'Invalid or expired link'}, status=400)


