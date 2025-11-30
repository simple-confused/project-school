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

from school.models import Student, User, FeeRecord
from django.db import transaction
from school.serializers.model_serializers import StudentSerializer
from school.permissions import IsSubscriptionActive, IsSuperUser, IsSchoolAdmin, IsStudentUser
from school.pagination import StandardResultsSetPagination

# Initialize loggers
logger = logging.getLogger('school.api')
logger_auth = logging.getLogger('school.auth')
logger_security = logging.getLogger('school.security')


class StudentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Student CRUD operations.
    
    Permissions:
    - Superuser: Access to all schools
    - School Admin: Full CRUD on own school's students
    - Staff: Read-only access to own school's students
    - Student: Read-only access to own record only
    
    Features:
    - Auto-filter by school
    - Search by admission_no, name, mobile, parent contact
    - Filter by classroom, enrollment_status, gender
    - Create user account for student login
    - Active/Inactive student lists
    """
    
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['classroom', 'enrollment_status', 'gender', 'school']
    search_fields = ['admission_no', 'first_name', 'last_name', 'mobile', 'parent_guardian_contact']
    ordering_fields = ['first_name', 'last_name', 'admission_no', 'created_at']
    ordering = ['first_name', 'last_name']
    pagination_class = StandardResultsSetPagination
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    
    def get_queryset(self):
        """
        Filter students by school and user role.
        """
        user = self.request.user
        
        if user.is_superuser:
            # Superuser sees all students
            return Student.objects.select_related('school', 'classroom').all()
        
        if user.role == 'student' and user.linked_student:
            # Students see only their own record
            return Student.objects.filter(id=user.linked_student.id)
        
        # School admin and staff see their school's students
        return Student.objects.filter(
            school=user.school
        ).select_related('school', 'classroom')
    
    def get_permissions(self):
        """
        Set permissions based on action and user role.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'create_user']:
            # Write operations require school_admin or superuser
            permission_classes = [IsAuthenticated, IsSubscriptionActive, IsSchoolAdmin | IsSuperUser]
        elif self.action in ['retrieve', 'list']:
            # Students can read their own data
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        else:
            # Custom actions default to authenticated users
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        
        return [permission() for permission in permission_classes]
    
    def list(self, request, *args, **kwargs):
        """List all students with pagination"""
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
        Create a new student.
        Validates unique admission_no within school.
        """
        try:
            school = request.user.school if not request.user.is_superuser else None
            admission_no = request.data.get('admission_no')
            
            # Log incoming data for debugging
            logger.info(f"Student creation attempt | Data: {request.data} | User: {request.user.username} | School: {school}")
            
            # Check for duplicate admission number in the same school
            if school and admission_no:
                existing = Student.objects.filter(
                    school=school,
                    admission_no=admission_no
                ).exists()
                
                if existing:
                    logger_security.warning(
                        f"Duplicate student admission_no attempt | Admission No: {admission_no} | "
                        f"School: {school.name} | By: {request.user.username}"
                    )
                    return Response({
                        'error': f'Student with admission number "{admission_no}" already exists in your school.'
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            serializer = self.get_serializer(data=request.data)
            
            # Try validation with detailed error logging
            if not serializer.is_valid():
                logger.error(f"Validation errors: {serializer.errors}")
                return Response({
                    'error': 'Validation failed',
                    'details': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            self.perform_create(serializer)
            
            logger.info(
                f"Student created | Admission No: {admission_no} | Name: {serializer.data.get('full_name')} (ID: {serializer.data['id']}) | "
                f"School: {school.name if school else 'By Superuser'} | By: {request.user.username}"
            )
            
            headers = self.get_success_headers(serializer.data)
            return Response({
                'message': 'Student created successfully',
                'student': serializer.data
            }, status=status.HTTP_201_CREATED, headers=headers)
            
        except AttributeError as e:
            logger.error(f"AttributeError in student creation: {str(e)} | User: {request.user.username}")
            return Response({
                'error': 'User does not have an associated school. Please contact administrator.'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Unexpected error in student creation: {str(e)} | User: {request.user.username}", exc_info=True)
            return Response({
                'error': 'An unexpected error occurred',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def perform_create(self, serializer):
        """
        Auto-assign school to student.
        """
        if self.request.user.is_superuser:
            # Superuser must provide school_id
            student = serializer.save()
        else:
            # Auto-assign school for school_admin
            student = serializer.save(school=self.request.user.school)
        
        logger.info(
            f"Student created: {student.full_name} (ID: {student.id})"
        )
    
    def retrieve(self, request, *args, **kwargs):
        """Get student details"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def update(self, request, *args, **kwargs):
        """Update student details"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # Check for duplicate admission_no if it's being changed
        admission_no = request.data.get('admission_no', instance.admission_no)
        
        if admission_no != instance.admission_no:
            existing = Student.objects.filter(
                school=instance.school,
                admission_no=admission_no
            ).exclude(id=instance.id).exists()
            
            if existing:
                return Response({
                    'error': f'Student with admission number "{admission_no}" already exists in your school.'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'message': 'Student updated successfully',
            'student': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete student.
        Delete student.
        Allow deletion even if fee/attendance records exist — related records will
        be removed by DB cascade. If a linked `User` account exists, delete that
        account first so no orphaned user remains.
        """
        instance = self.get_object()
        student_name = f"{instance.first_name} {instance.last_name}"
        # If there's a linked user account, delete it first. Deleting the student
        # will also cascade-delete any related fee/attendance records at the DB level.
        linked_user = User.objects.filter(linked_student=instance).first()
        fee_count = instance.fee_records.count()
        attendance_count = instance.attendance_records.count()

        with transaction.atomic():
            if linked_user:
                linked_user_info = f"{linked_user.username} (ID: {linked_user.id})"
                linked_user.delete()
                logger.info(
                    f"Deleted linked user account | User: {linked_user_info} | "
                    f"For Student: {student_name} (ID: {instance.id}) | By: {request.user.username}"
                )

            self.perform_destroy(instance)

        logger.info(
            f"Student deleted | Name: {student_name} (ID: {instance.id}) | "
            f"Removed {fee_count} fee record(s) and {attendance_count} attendance record(s) | "
            f"By: {request.user.username}"
        )

        return Response({
            'message': f'Student "{student_name}" and linked user (if any) deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """
        GET /api/v1/school/students/active/
        
        List all active students.
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(
            enrollment_status='active'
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
    def inactive(self, request):
        """
        GET /api/v1/school/students/inactive/
        
        List all inactive students.
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(
            enrollment_status='inactive'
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
        POST /api/v1/school/students/{id}/create-user/
        
        Create login credentials for a student.
        
        Request Body:
        {
            "username": "student_username",
            "password": "secure_password"
        }
        """
        student = self.get_object()
        
        # Check if student already has a user account
        existing_user = User.objects.filter(linked_student=student).first()
        if existing_user:
            return Response({
                'error': f'Student already has a user account with username: {existing_user.username}'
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
                f"Student user creation attempt with duplicate username | Username: {username} | "
                f"Student: {student.full_name} (ID: {student.id}) | By: {request.user.username}"
            )
            return Response({
                'error': f'Username "{username}" is already taken. Please choose a different username.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create user account
        try:
            user = User.objects.create(
                username=username,
                password=make_password(password),
                school=student.school,
                role='student',
                linked_student=student
            )
            
            logger_auth.info(
                f"Student user account created | Username: {username} (User ID: {user.id}) | "
                f"Student: {student.full_name} (ID: {student.id}) | "
                f"School: {student.school.name} | By: {request.user.username}"
            )
            
            return Response({
                'message': 'User account created successfully',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'role': user.role,
                    'student': {
                        'id': student.id,
                        'name': f"{student.first_name} {student.last_name}",
                        'admission_no': student.admission_no
                    }
                }
            }, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response({
                'error': f'Failed to create user account: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def by_classroom(self, request):
        """
        GET /api/v1/school/students/by-classroom/?classroom_id=1
        
        List students in a specific classroom.
        """
        classroom_id = request.query_params.get('classroom_id')
        
        if not classroom_id:
            return Response({
                'error': 'classroom_id query parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.filter_queryset(self.get_queryset()).filter(
            classroom_id=classroom_id
        )
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'classroom_id': classroom_id,
            'results': serializer.data
        })
