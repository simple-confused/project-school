import logging
from rest_framework import viewsets, status, filters
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth.hashers import make_password
from datetime import datetime
from decimal import Decimal

from school.models import Staff, User, SalaryRecord
from school.serializers.model_serializers import StaffSerializer
from school.permissions import IsSubscriptionActive, IsSuperUser, IsSchoolAdmin, IsStaffUser
from school.pagination import StandardResultsSetPagination
from django.db import transaction

# Initialize loggers
logger = logging.getLogger('school.api')
logger_auth = logging.getLogger('school.auth')
logger_security = logging.getLogger('school.security')


class StaffViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Staff CRUD operations.
    
    Permissions:
    - Superuser: Access to all schools
    - School Admin: Full CRUD on own school's staff
    - Staff: Read-only access to own record only
    - Student: No access
    
    Features:
    - Auto-filter by school
    - Search by name, designation, mobile
    - Filter by employment_status, designation
    - Create user account for staff login
    - Active/Resigned staff lists
    """
    
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employment_status', 'designation', 'school']
    search_fields = ['name', 'designation', 'mobile', 'qualifications']
    ordering_fields = ['name', 'designation', 'joining_date', 'created_at']
    ordering = ['name']
    pagination_class = StandardResultsSetPagination
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    
    def get_queryset(self):
        """
        Filter staff by school and user role.
        """
        user = self.request.user
        
        if user.is_superuser:
            # Superuser sees all staff
            return Staff.objects.select_related('school').all()
        
        if user.role == 'staff' and user.linked_staff:
            # Staff sees only their own record
            return Staff.objects.filter(id=user.linked_staff.id)
        
        # School admin sees their school's staff
        return Staff.objects.filter(school=user.school).select_related('school')
    
    def get_permissions(self):
        """
        Set permissions based on action and user role.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'create_user']:
            # Write operations require school_admin or superuser
            permission_classes = [IsAuthenticated, IsSubscriptionActive, IsSchoolAdmin | IsSuperUser]
        elif self.action in ['list', 'retrieve', 'active', 'resigned']:
            # Read operations
            if self.request.user.role == 'staff':
                # Staff can only view their own record
                permission_classes = [IsAuthenticated, IsSubscriptionActive, IsStaffUser]
            else:
                # School admin or superuser
                permission_classes = [IsAuthenticated, IsSubscriptionActive]
        else:
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        
        return [permission() for permission in permission_classes]
    
    def list(self, request, *args, **kwargs):
        """List all staff with pagination"""
        queryset = self.filter_queryset(self.get_queryset())
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })
    
    def create(self, request, *args, **kwargs):
        """
        Create a new staff member.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        school = request.user.school if not request.user.is_superuser else serializer.instance.school
        logger.info(
            f"Staff created | Name: {serializer.data.get('name')} (ID: {serializer.data['id']}) | "
            f"Designation: {serializer.data.get('designation')} | "
            f"School: {school.name if school else 'By Superuser'} | By: {request.user.username}"
        )
        
        headers = self.get_success_headers(serializer.data)
        return Response({
            'message': 'Staff created successfully',
            'staff': serializer.data
        }, status=status.HTTP_201_CREATED, headers=headers)
    
    def perform_create(self, serializer):
        """
        Auto-assign school to staff.
        """
        if self.request.user.is_superuser:
            # Superuser must provide school_id
            staff = serializer.save()
        else:
            # Auto-assign school for school_admin
            staff = serializer.save(school=self.request.user.school)
        
        logger.info(
            f"Staff created: {staff.name} (ID: {staff.id})"
        )
    
    def retrieve(self, request, *args, **kwargs):
        """Get staff details"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'staff': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        """Update staff details"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        logger.info(
            f"Staff updated | Name: {instance.name} (ID: {instance.id}) | "
            f"School: {instance.school.name} | By: {request.user.username} | Changes: {request.data.keys()}"
        )
        
        return Response({
            'message': 'Staff updated successfully',
            'staff': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete staff.
        Delete staff. Allow deletion even if salary/attendance records exist — related
        records will be removed by DB cascade. Keep the linked-user protection in place.
        """
        instance = self.get_object()
        # If there's a linked user account, delete it first. Deleting the staff
        # will also cascade-delete related salary/attendance records at DB level.
        linked_user = User.objects.filter(linked_staff=instance).first()
        salary_count = instance.salary_records.count()
        attendance_count = instance.attendance_records.count()

        staff_name = instance.name
        staff_id = instance.id
        school_name = instance.school.name

        with transaction.atomic():
            if linked_user:
                linked_user_info = f"{linked_user.username} (ID: {linked_user.id})"
                linked_user.delete()
                logger.info(
                    f"Deleted linked user account | User: {linked_user_info} | "
                    f"For Staff: {staff_name} (ID: {staff_id}) | By: {request.user.username}"
                )

            self.perform_destroy(instance)

        logger.info(
            f"Staff deleted | Name: {staff_name} (ID: {staff_id}) | "
            f"Removed {salary_count} salary record(s) and {attendance_count} attendance record(s) | "
            f"School: {school_name} | By: {request.user.username}"
        )

        return Response({
            'message': f'Staff "{staff_name}" and linked user (if any) deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """
        GET /api/v1/school/staff/active/
        
        List all active staff members.
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(
            employment_status='active'
        )
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def resigned(self, request):
        """
        GET /api/v1/school/staff/resigned/
        
        List all resigned staff members.
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(
            employment_status='resigned'
        )
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def create_user(self, request, pk=None):
        """
        POST /api/v1/school/staff/{id}/create-user/
        
        Create login credentials for a staff member.
        
        Request Body:
        {
            "username": "staff_username",
            "password": "secure_password"
        }
        """
        staff = self.get_object()
        
        # Check if staff already has a user account
        existing_user = User.objects.filter(linked_staff=staff).first()
        if existing_user:
            return Response({
                'error': f'Staff already has a user account with username: {existing_user.username}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({
                'error': 'Both username and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            logger_security.warning(
                f"Staff user creation attempt with duplicate username | Username: {username} | "
                f"Staff: {staff.name} (ID: {staff.id}) | By: {request.user.username}"
            )
            return Response({
                'error': f'Username "{username}" is already taken. Please choose a different username.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create user account
        try:
            user = User.objects.create(
                username=username,
                password=make_password(password),
                school=staff.school,
                role='staff',
                linked_staff=staff
            )
            
            logger_auth.info(
                f"Staff user account created | Username: {username} (User ID: {user.id}) | "
                f"Staff: {staff.name} (ID: {staff.id}) | "
                f"School: {staff.school.name} | By: {request.user.username}"
            )
            
            return Response({
                'message': 'User account created successfully',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'role': user.role,
                    'staff': {
                        'id': staff.id,
                        'name': staff.name,
                        'designation': staff.designation
                    }
                }
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(
                f"Staff user creation failed | Staff: {staff.name} (ID: {staff.id}) | "
                f"Error: {str(e)} | By: {request.user.username}",
                exc_info=True
            )
            return Response({
                'error': 'Failed to create user account. Please try again.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
