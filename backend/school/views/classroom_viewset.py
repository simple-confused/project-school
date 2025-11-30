import logging
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count

from school.models import ClassRoom
from school.serializers.model_serializers import ClassRoomSerializer
from school.permissions import IsSubscriptionActive, IsSuperUser, IsSchoolAdmin
from school.pagination import StandardResultsSetPagination

# Initialize loggers
logger = logging.getLogger('school.api')
logger_security = logging.getLogger('school.security')


class ClassRoomViewSet(viewsets.ModelViewSet):
    """
    ViewSet for ClassRoom CRUD operations.
    
    Permissions:
    - Superuser: Access to all schools
    - School Admin: Full CRUD on own school's classrooms
    - Staff/Student: Read-only access to own school's classrooms
    
    Features:
    - Auto-filter by school
    - Search by name, section
    - Ordering by name
    - Show student count
    - Prevent duplicate class-section combinations
    """
    
    queryset = ClassRoom.objects.all()
    serializer_class = ClassRoomSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['section', 'school']
    search_fields = ['name', 'section']
    ordering_fields = ['name', 'section', 'created_at']
    ordering = ['name']
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """
        Filter classrooms by school.
        Superuser can see all, others see only their school's classrooms.
        """
        if self.request.user.is_superuser:
            return ClassRoom.objects.all().annotate(students_count=Count('students'))
        
        return ClassRoom.objects.filter(
            school=self.request.user.school
        ).annotate(students_count=Count('students'))
    
    def get_permissions(self):
        """
        Set permissions based on action.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            # Write operations require school_admin or superuser
            permission_classes = [IsAuthenticated, IsSubscriptionActive, IsSchoolAdmin | IsSuperUser]
        else:
            # Read operations allowed for all authenticated users
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        
        return [permission() for permission in permission_classes]
    
    def list(self, request, *args, **kwargs):
        """List all classrooms with student count"""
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
        Create a new classroom.
        Validates duplicate class-section combinations.
        """
        try:
            school = request.user.school if not request.user.is_superuser else None
            name = request.data.get('name')
            section = request.data.get('section')
            
            # Log incoming data for debugging
            logger.info(f"ClassRoom creation attempt | Data: {request.data} | User: {request.user.username} | School: {school}")
            
            # Check for duplicate class-section combination
            if school:
                existing = ClassRoom.objects.filter(
                    school=school,
                    name=name,
                    section=section
                ).exists()
                
                if existing:
                    logger_security.warning(
                        f"Duplicate classroom creation attempt | School: {school.name} | "
                        f"Class: {name}-{section} | By: {request.user.username}"
                    )
                    return Response({
                        'error': f'ClassRoom with name "{name}" and section "{section}" already exists in your school.'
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
                f"ClassRoom created | Name: {name}-{section} (ID: {serializer.data['id']}) | "
                f"School: {school.name if school else 'By Superuser'} | By: {request.user.username}"
            )
            
            headers = self.get_success_headers(serializer.data)
            return Response({
                'message': 'ClassRoom created successfully',
                'classroom': serializer.data
            }, status=status.HTTP_201_CREATED, headers=headers)
            
        except AttributeError as e:
            logger.error(f"AttributeError in classroom creation: {str(e)} | User: {request.user.username}")
            return Response({
                'error': 'User does not have an associated school. Please contact administrator.'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Unexpected error in classroom creation: {str(e)} | User: {request.user.username}", exc_info=True)
            return Response({
                'error': 'An unexpected error occurred',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def perform_create(self, serializer):
        """
        Auto-assign school to classroom.
        """
        if self.request.user.is_superuser:
            # Superuser must provide school_id
            serializer.save()
        else:
            # Auto-assign school for school_admin
            serializer.save(school=self.request.user.school)
    
    def retrieve(self, request, *args, **kwargs):
        """Get classroom details with student count"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        
        # Add student count
        data = serializer.data
        data['students_count'] = instance.students.count()
        
        return Response(data)
    
    def update(self, request, *args, **kwargs):
        """Update classroom details"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # Check for duplicate if name/section is being changed
        name = request.data.get('name', instance.name)
        section = request.data.get('section', instance.section)
        
        if name != instance.name or section != instance.section:
            existing = ClassRoom.objects.filter(
                school=instance.school,
                name=name,
                section=section
            ).exclude(id=instance.id).exists()
            
            if existing:
                return Response({
                    'error': f'ClassRoom with name "{name}" and section "{section}" already exists in your school.'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'message': 'ClassRoom updated successfully',
            'classroom': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete classroom.
        Prevent deletion if classroom has students.
        """
        instance = self.get_object()
        student_count = instance.students.count()
        
        if student_count > 0:
            logger_security.warning(
                f"Classroom deletion attempt blocked | Class: {instance.name}-{instance.section} (ID: {instance.id}) | "
                f"Has {student_count} students | School: {instance.school.name} | By: {request.user.username}"
            )
            return Response({
                'error': f'Cannot delete classroom. It has {student_count} student(s) enrolled. Please reassign students first.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        classroom_name = f"{instance.name} - {instance.section}"
        classroom_id = instance.id
        school_name = instance.school.name
        self.perform_destroy(instance)
        
        logger.info(
            f"ClassRoom deleted | Name: {classroom_name} (ID: {classroom_id}) | "
            f"School: {school_name} | By: {request.user.username}"
        )
        
        return Response({
            'message': f'ClassRoom "{classroom_name}" deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['get'])
    def with_students(self, request):
        """
        GET /api/v1/school/classrooms/with-students/
        
        List classrooms that have at least one student enrolled.
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(
            students_count__gt=0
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
    def empty(self, request):
        """
        GET /api/v1/school/classrooms/empty/
        
        List empty classrooms (no students enrolled).
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(
            students_count=0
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
    
    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        """
        GET /api/v1/school/classrooms/{id}/students/
        
        Get all students in a specific classroom.
        """
        classroom = self.get_object()
        students = classroom.students.all()
        
        # Import here to avoid circular import
        from school.serializers.model_serializers import StudentSerializer
        
        serializer = StudentSerializer(students, many=True)
        return Response({
            'classroom': {
                'id': classroom.id,
                'name': classroom.name,
                'section': classroom.section
            },
            'students_count': students.count(),
            'students': serializer.data
        })
