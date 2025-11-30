import logging
from rest_framework import viewsets, status, filters
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
import django_filters

from school.models import Visitor
from school.serializers.model_serializers import VisitorSerializer
from school.permissions import IsSubscriptionActive, IsGuardOrSchoolAdmin
from school.pagination import StandardResultsSetPagination

logger = logging.getLogger('school.api')


class VisitorViewSet(viewsets.ModelViewSet):
    """CRUD for Visitor records. Guards and school admins can manage visitors."""
    queryset = Visitor.objects.all()
    serializer_class = VisitorSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    # Use a custom FilterSet to support partial name matching and exact date filtering
    filterset_fields = ['school', 'guard', 'date']
    class VisitorFilter(django_filters.FilterSet):
        name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
        date = django_filters.DateFilter(field_name='date')

    filterset_class = VisitorFilter
    search_fields = ['name', 'contact_no', 'purpose', 'vehicle_no']
    ordering_fields = ['date', 'time_in']
    ordering = ['-date', 'time_in']
    pagination_class = StandardResultsSetPagination
    parser_classes = [JSONParser]

    def get_permissions(self):
        """Allow only guards and school_admin to perform write actions."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthenticated, IsSubscriptionActive, IsGuardOrSchoolAdmin]
        else:
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        user = self.request.user
        qs = Visitor.objects.select_related('school', 'guard').all()
        if user.is_superuser:
            return qs
        
        # Both guards and school admins see all visitors from their school
        return qs.filter(school=user.school)

    def perform_create(self, serializer):
        # Auto-assign school and time_in for non-superusers
        from django.utils import timezone
        # Get current local time formatted as HH:MM:SS
        current_time = timezone.localtime(timezone.now()).strftime('%H:%M:%S')
        if self.request.user.is_superuser:
            serializer.save(time_in=current_time)
        else:
            serializer.save(school=self.request.user.school, time_in=current_time)

    @action(detail=False, methods=['get'])
    def by_date(self, request):
        """GET /api/.../visitors/by_date/?date=YYYY-MM-DD - list visitors on a specific date"""
        date = request.query_params.get('date')
        if not date:
            return Response({'error': 'date query parameter is required (YYYY-MM-DD)'}, status=status.HTTP_400_BAD_REQUEST)

        queryset = self.filter_queryset(self.get_queryset()).filter(date=date)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response({'count': queryset.count(), 'results': serializer.data})
