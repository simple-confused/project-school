import logging
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.utils.dateparse import parse_date
from datetime import timedelta

from ..models import School
from ..serializers import SchoolSerializer
from ..permissions import IsSuperUser
from ..pagination import StandardResultsSetPagination

# Initialize loggers
logger = logging.getLogger('school.api')
logger_security = logging.getLogger('school.security')


class SchoolViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Schools Management (Superuser only).
    
    Provides CRUD operations and custom actions:
    - start_subscription: Activate school subscription
    - end_subscription: Deactivate school subscription
    - inactive: List inactive schools
    - expiring_soon: List schools with subscription expiring within 7 days
    """
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    permission_classes = [IsAuthenticated, IsSuperUser]
    pagination_class = StandardResultsSetPagination
    
    # Filtering, Searching, Ordering
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['active']
    search_fields = ['name', 'mobile']
    ordering_fields = ['name', 'created_at', 'subscription_end', 'payment_amount']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Superuser sees all schools.
        Already enforced by IsSuperUser permission.
        """
        return School.objects.all()
    
    def create(self, request, *args, **kwargs):
        """
        Create a new school.
        School starts as inactive by default.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        logger.info(
            f"School created | Name: {serializer.data['name']} (ID: {serializer.data['id']}) | "
            f"By: {request.user.username} | IP: {request.META.get('REMOTE_ADDR')}"
        )
        
        headers = self.get_success_headers(serializer.data)
        return Response({
            'message': 'School created successfully',
            'school': serializer.data
        }, status=status.HTTP_201_CREATED, headers=headers)
    
    def update(self, request, *args, **kwargs):
        """Update school details"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        logger.info(
            f"School updated | Name: {instance.name} (ID: {instance.id}) | "
            f"By: {request.user.username} | Changes: {request.data.keys()}"
        )
        
        return Response({
            'message': 'School updated successfully',
            'school': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """Delete school"""
        instance = self.get_object()
        school_name = instance.name
        school_id = instance.id
        self.perform_destroy(instance)
        
        logger_security.warning(
            f"School deleted | Name: {school_name} (ID: {school_id}) | "
            f"By: {request.user.username} | IP: {request.META.get('REMOTE_ADDR')}"
        )
        
        return Response({
            'message': f'School "{school_name}" deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['post'])
    def start_subscription(self, request, pk=None):
        """
        POST /api/v1/school/schools/{id}/start-subscription/
        
        Activate school subscription with start and end dates.
        
        Request Body:
        {
            "subscription_start": "2025-11-01",
            "subscription_end": "2026-11-01",
            "payment_amount": 30000.00
        }
        """
        school = self.get_object()
        
        subscription_start = request.data.get('subscription_start')
        subscription_end = request.data.get('subscription_end')
        payment_amount = request.data.get('payment_amount')
        
        if not subscription_start or not subscription_end:
            logger_security.warning(
                f"Subscription activation attempt without dates | School: {school.name} (ID: {school.id}) | "
                f"By: {request.user.username}"
            )
            return Response({
                'error': 'Both subscription_start and subscription_end are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Parse date strings to date objects
        try:
            if isinstance(subscription_start, str):
                subscription_start = parse_date(subscription_start)
                if subscription_start is None:
                    raise ValueError("Invalid subscription_start format")
            if isinstance(subscription_end, str):
                subscription_end = parse_date(subscription_end)
                if subscription_end is None:
                    raise ValueError("Invalid subscription_end format")
        except (ValueError, TypeError) as e:
            logger_security.warning(
                f"Invalid date format in subscription activation | School: {school.name} (ID: {school.id}) | "
                f"Error: {str(e)} | By: {request.user.username}"
            )
            return Response({
                'error': 'Invalid date format. Expected YYYY-MM-DD'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update school
        school.subscription_start = subscription_start
        school.subscription_end = subscription_end
        school.active = True
        
        if payment_amount:
            school.payment_amount = payment_amount
            school.last_payment_date = timezone.now().date()
        
        school.save()
        
        logger.info(
            f"Subscription activated | School: {school.name} (ID: {school.id}) | "
            f"Period: {subscription_start} to {subscription_end} | "
            f"Payment: {payment_amount if payment_amount else 'N/A'} | By: {request.user.username}"
        )
        
        serializer = self.get_serializer(school)
        return Response({
            'message': f'Subscription activated for {school.name}',
            'school': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def end_subscription(self, request, pk=None):
        """
        POST /api/v1/school/schools/{id}/end-subscription/
        
        Deactivate school subscription and set expiration date to now.
        """
        from django.utils import timezone
        
        school = self.get_object()
        
        school.active = False
        school.subscription_end = timezone.now()
        school.save()
        
        logger.info(
            f"Subscription deactivated | School: {school.name} (ID: {school.id}) | "
            f"Ended on: {school.subscription_end} | "
            f"By: {request.user.username}"
        )
        
        serializer = self.get_serializer(school)
        return Response({
            'message': f'Subscription deactivated for {school.name}',
            'school': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def inactive(self, request):
        """
        GET /api/v1/school/schools/inactive/
        
        List all inactive schools.
        """
        inactive_schools = self.get_queryset().filter(active=False)
        
        page = self.paginate_queryset(inactive_schools)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(inactive_schools, many=True)
        return Response({
            'count': inactive_schools.count(),
            'schools': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def expiring_soon(self, request):
        """
        GET /api/v1/school/schools/expiring-soon/
        
        List schools with subscription expiring within 7 days.
        """
        today = timezone.now().date()
        expiring_date = today + timedelta(days=7)
        
        expiring_schools = self.get_queryset().filter(
            subscription_end__gte=today,
            subscription_end__lte=expiring_date,
            active=True
        ).order_by('subscription_end')
        
        page = self.paginate_queryset(expiring_schools)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(expiring_schools, many=True)
        return Response({
            'count': expiring_schools.count(),
            'schools': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def expired(self, request):
        """
        GET /api/v1/school/schools/expired/
        
        List schools with expired subscriptions (active but subscription_end passed).
        """
        today = timezone.now().date()
        
        expired_schools = self.get_queryset().filter(
            subscription_end__lt=today,
            active=True
        ).order_by('subscription_end')
        
        page = self.paginate_queryset(expired_schools)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(expired_schools, many=True)
        return Response({
            'count': expired_schools.count(),
            'schools': serializer.data
        })
