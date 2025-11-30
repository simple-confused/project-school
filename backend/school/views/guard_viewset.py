import logging
from rest_framework import viewsets, status, filters
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction

from school.models import Guard, User
from school.serializers.model_serializers import GuardSerializer
from school.permissions import IsSubscriptionActive, IsSuperUser, IsSchoolAdmin
from school.pagination import StandardResultsSetPagination

logger = logging.getLogger('school.api')


class GuardViewSet(viewsets.ModelViewSet):
    """CRUD for Guard profiles"""
    queryset = Guard.objects.all()
    serializer_class = GuardSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['school']
    search_fields = ['name', 'mobile', 'employee_id']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    pagination_class = StandardResultsSetPagination
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Guard.objects.select_related('school').all()
        return Guard.objects.filter(school=user.school).select_related('school')

    def perform_create(self, serializer):
        # Extract password from validated data
        password = serializer.validated_data.pop('password', None)
        
        with transaction.atomic():
            if self.request.user.is_superuser:
                guard = serializer.save()
            else:
                guard = serializer.save(school=self.request.user.school)
            
            # Create user account for the guard (only if school_admin or superuser)
            if self.request.user.role in ['school_admin', 'superuser']:
                # Generate username from guard name and employee_id
                username = f"{guard.name.lower().replace(' ', '_')}_{guard.employee_id or guard.id}"
                
                # Check if username exists, if so append guard.id
                if User.objects.filter(username=username).exists():
                    username = f"{username}_{guard.id}"
                
                # Create user account
                user = User.objects.create(
                    username=username,
                    school=guard.school,
                    role='guard',
                    linked_guard=guard
                )
                # Set password from request or default
                if password:
                    user.set_password(password)
                else:
                    user.set_password(f"guard{guard.id}@{guard.school.id}")
                user.save()
                
                logger.info(f"Created guard user account: {username} for guard {guard.id}")
